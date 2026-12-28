"""Texture-preserving perspective document compositor for TI-OPP-001.

V2 keeps the photographed paper surface, inpaints only the original printed
marks, places controlled typography in the paper plane, and restores manually
outlined foreground hands/pen. The raw source image is never modified.
"""
from __future__ import annotations
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

PAPER_QUAD = [(363, 220), (602, 255), (447, 550), (204, 476)]
SCREEN_QUAD = [(574, 72), (874, 101), (832, 282), (548, 253)]

# Manual foreground contours traced against the V0.4 source photograph.
LEFT_HAND = [
    (135,376),(145,352),(167,336),(195,328),(219,328),(245,336),
    (268,345),(292,346),(309,353),(319,364),(311,375),(294,380),
    (278,392),(255,407),(226,421),(194,425),(165,418),(145,402)
]
RIGHT_HAND = [
    (478,430),(494,416),(514,404),(534,407),(555,417),(576,436),
    (589,458),(591,482),(585,511),(568,543),(548,570),(524,575),
    (505,563),(490,540),(480,514),(470,486),(464,458)
]
PEN_POLYGON = [
    (567,334),(574,330),(580,333),(570,355),(562,374),(552,394),
    (541,416),(535,428),(526,421),(535,399),(544,379),(554,356)
]

def _font(size: int, bold: bool=False):
    try:
        from matplotlib import font_manager
        prop = font_manager.FontProperties(family="DejaVu Sans",
                                           weight="bold" if bold else "regular")
        path = font_manager.findfont(prop, fallback_to_default=True)
        return ImageFont.truetype(path, size)
    except Exception:
        try:
            path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
            return ImageFont.truetype(path, size)
        except OSError:
            return ImageFont.load_default()

def _homography(quad, width, height):
    src = np.asarray(quad, np.float32)
    dst = np.asarray([(0,0),(width-1,0),(width-1,height-1),(0,height-1)], np.float32)
    H = cv2.getPerspectiveTransform(src, dst)
    H_inv = cv2.getPerspectiveTransform(dst, src)
    return H, H_inv

def _draw_form_on_photographed_surface(page_bgr: np.ndarray,
                                            protected_foreground: np.ndarray | None = None) -> np.ndarray:
    h, w = page_bgr.shape[:2]
    gray = cv2.cvtColor(page_bgr, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(page_bgr, cv2.COLOR_BGR2HSV)

    # Reconstruct the photographed paper's smooth illumination field from only
    # clean, bright paper pixels. This avoids the ghost letters left by inpainting
    # long, dense pseudo-text lines. Add subtle grain measured from those pixels.
    valid = (gray > 214) & (hsv[:,:,1] < 58)
    valid[:35,:] = False
    valid[-55:,:] = False
    valid[:,:45] = False
    valid[:, -45:] = False
    protected = np.zeros((h,w),np.uint8)
    if protected_foreground is not None:
        protected = cv2.dilate(
            protected_foreground.astype(np.uint8),
            cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)), iterations=1)
        valid[protected > 0] = False

    yy, xx = np.mgrid[0:h,0:w].astype(np.float32)
    xn = (xx / max(w-1,1))*2.0 - 1.0
    yn = (yy / max(h-1,1))*2.0 - 1.0
    design = np.stack([np.ones_like(xn),xn,yn,xn*xn,xn*yn,yn*yn],axis=-1).reshape(-1,6)
    coords = np.flatnonzero(valid[::4,::4].reshape(-1))
    sample_grid = valid[::4,::4]
    sy, sx = np.where(sample_grid)
    sample_design = np.stack([
        np.ones_like(sx,dtype=np.float32),
        (sx*4/max(w-1,1))*2-1,
        (sy*4/max(h-1,1))*2-1,
        ((sx*4/max(w-1,1))*2-1)**2,
        ((sx*4/max(w-1,1))*2-1)*((sy*4/max(h-1,1))*2-1),
        ((sy*4/max(h-1,1))*2-1)**2
    ],axis=1).astype(np.float32)
    if len(sx) < 100:
        raise RuntimeError("Not enough clean paper pixels to estimate the paper surface.")
    model = np.empty((h,w,3),np.float32)
    residuals=[]
    for ch in range(3):
        values=page_bgr[::4,::4,ch][sample_grid].astype(np.float32)
        coeff, *_ = np.linalg.lstsq(sample_design,values,rcond=None)
        model[:,:,ch]=(design @ coeff).reshape(h,w)
        residuals.append(values-sample_design@coeff)
    noise_std=float(np.clip(np.median([np.std(x) for x in residuals]),0.6,2.0))
    rng=np.random.default_rng(20261228)
    grain=rng.normal(0,noise_std,(h,w,1)).astype(np.float32)
    # A tiny low-frequency component gives the paper a natural, non-digital feel.
    coarse=rng.normal(0,0.45,(max(2,h//36),max(2,w//36))).astype(np.float32)
    coarse=cv2.resize(coarse,(w,h),interpolation=cv2.INTER_CUBIC)[...,None]
    paper_surface=np.clip(model+grain+coarse,np.percentile(gray[valid],5),np.percentile(gray[valid],95))
    paper_surface=np.repeat(paper_surface,3,axis=2).astype(np.uint8) if paper_surface.shape[2]==1 else paper_surface.astype(np.uint8)
    # Model channels independently; retain realistic BGR paper tint.
    for ch in range(3):
        paper_surface[:,:,ch]=np.clip(model[:,:,ch]+grain[:,:,0]+coarse[:,:,0],0,255).astype(np.uint8)

    # Replace the printed body but feather the transition before the hand masks.
    body_alpha=np.zeros((h,w),np.uint8)
    cv2.rectangle(body_alpha,(48,238),(952,1178),255,-1)
    body_alpha=cv2.GaussianBlur(body_alpha,(0,0),12).astype(np.float32)/255.0
    body_alpha[protected > 0]=0.0
    cleaned=np.clip(page_bgr.astype(np.float32)*(1-body_alpha[:,:,None])+
                    paper_surface.astype(np.float32)*body_alpha[:,:,None],0,255).astype(np.uint8)

    # Draw print with transparent background so the reconstructed paper texture,
    # illumination and subtle photographed grain remain visible beneath it.
    overlay = Image.new("RGBA",(w,h),(0,0,0,0))
    d = ImageDraw.Draw(overlay)
    navy = (27,57,88,255)
    ink = (43,55,68,242)
    muted = (70,84,100,238)
    line = (105,119,132,195)
    pale = (222,231,238,165)

    # A compact heading placed over the original blue band.
    d.rounded_rectangle((105,119,925,229), radius=8, fill=navy)
    d.text((143,151),"SCHOLARSHIP APPLICATION",font=_font(43,True),fill=(255,255,255,255))

    # Clearly recognizable but deliberately sparse fields; no invented data.
    d.rounded_rectangle((92,278,925,333),radius=7,fill=pale)
    d.text((118,291),"01   APPLICANT INFORMATION",font=_font(28,True),fill=(27,57,88,245))

    def field(x,y,label,width):
        d.text((x,y),label,font=_font(26,True),fill=muted)
        d.line((x,y+54,x+width,y+54),fill=line,width=2)

    field(112,355,"FULL NAME",330)
    field(520,355,"DATE OF BIRTH",340)
    field(112,425,"EMAIL ADDRESS",330)
    field(520,425,"PHONE NUMBER",340)
    field(112,495,"CURRENT INSTITUTION",748)
    field(112,565,"PROGRAMME OF STUDY",470)
    field(635,565,"STUDY LEVEL",225)

    d.rounded_rectangle((92,645,925,700),radius=7,fill=pale)
    d.text((118,658),"02   ACADEMIC BACKGROUND",font=_font(28,True),fill=(27,57,88,245))
    field(112,723,"MOST RECENT QUALIFICATION",748)
    field(112,793,"INSTITUTION ATTENDED",470)
    field(635,793,"GRADUATION YEAR",225)

    d.rounded_rectangle((92,873,925,928),radius=7,fill=pale)
    d.text((118,886),"03   REQUIRED DOCUMENTS",font=_font(28,True),fill=(27,57,88,245))
    for x,y,label in [(115,952,"Academic transcript"),(520,952,"Motivation letter"),
                      (115,1010,"Proof of enrolment"),(520,1010,"Identity document")]:
        d.rounded_rectangle((x,y,x+23,y+23),radius=3,outline=(47,100,145,220),width=3)
        d.text((x+36,y-2),label,font=_font(24),fill=ink)

    d.text((112,1090),"APPLICANT SIGNATURE",font=_font(18,True),fill=muted)
    d.line((112,1137,450,1137),fill=line,width=2)
    d.text((620,1090),"DATE",font=_font(18,True),fill=muted)
    d.line((620,1137,860,1137),fill=line,width=2)

    # Merge onto the inpainted, photographed page; 87% opacity keeps paper grain.
    merged = Image.alpha_composite(Image.fromarray(cv2.cvtColor(cleaned,cv2.COLOR_BGR2RGB)).convert("RGBA"),overlay)
    return cv2.cvtColor(np.asarray(merged.convert("RGB")),cv2.COLOR_RGB2BGR)

def _draw_portal(width=1000,height=600):
    im = Image.new("RGB",(width,height),(246,248,251))
    d = ImageDraw.Draw(im)
    navy=(24,53,84); blue=(48,105,153); ink=(42,54,68); muted=(103,117,132)
    border=(218,226,234); white=(255,255,255)
    d.rectangle((0,0,width,48),fill=(235,239,244))
    for i,c in enumerate(((204,91,83),(222,174,75),(91,157,108))):
        d.ellipse((18+i*24,16,31+i*24,29),fill=c)
    d.rounded_rectangle((110,9,840,39),radius=12,fill=white,outline=border,width=1)
    d.text((128,15),"scholarship portal  /  application",font=_font(16),fill=muted)
    d.rectangle((0,48,width,112),fill=navy)
    d.text((40,67),"SCHOLARSHIP PORTAL",font=_font(30,True),fill=white)
    d.text((790,76),"ACCOUNT",font=_font(17,True),fill=(230,237,244))
    d.text((42,133),"My application",font=_font(34,True),fill=ink)
    d.text((42,202),"PROGRESS",font=_font(18,True),fill=muted)
    d.rounded_rectangle((42,239,955,253),radius=7,fill=(224,230,237))
    d.rounded_rectangle((42,239,490,253),radius=7,fill=blue)
    # Sidebar steps.
    d.rounded_rectangle((40,280,285,570),radius=10,fill=white,outline=border,width=2)
    steps=[("1","Personal profile"),("2","Application details"),("3","Upload documents"),("4","Review & submit")]
    for i,(num,label) in enumerate(steps):
        y=310+i*62
        d.ellipse((58,y,88,y+30),fill=blue if i==1 else (231,237,242))
        d.text((69,y+5),num,font=_font(16,True),fill=white if i==1 else muted)
        d.text((100,y+5),label,font=_font(18,i==1),fill=ink if i==1 else muted)
    # Form panel.
    d.rounded_rectangle((310,280,960,570),radius=10,fill=white,outline=border,width=2)
    d.text((340,305),"Application details",font=_font(22,True),fill=ink)
    d.text((340,340),"Complete the required fields to continue.",font=_font(14),fill=muted)
    def sf(x,y,label,width):
        d.text((x,y),label,font=_font(13,True),fill=muted)
        d.rounded_rectangle((x,y+22,x+width,y+58),radius=5,fill=white,outline=border,width=1)
    sf(340,385,"PROGRAMME OF STUDY",270)
    sf(650,385,"INSTITUTION",275)
    sf(340,460,"STUDY LEVEL",270)
    sf(650,460,"START YEAR",275)
    d.rounded_rectangle((340,535,920,558),radius=5,fill=(235,242,247))
    d.text((355,539),"NEXT STEP: UPLOAD DOCUMENTS",font=_font(12,True),fill=blue)
    return im

def _page_mask(size,quad,blur=0.8):
    w,h=size
    m=np.zeros((h,w),np.uint8)
    cv2.fillPoly(m,[np.asarray(quad,np.int32)],255)
    if blur:
        m=cv2.GaussianBlur(m,(0,0),blur)
    return m.astype(np.float32)/255.0

def _restore_foreground_hands(base,original):
    h,w=base.shape[:2]
    mask=np.zeros((h,w),np.uint8)
    for poly in (LEFT_HAND,RIGHT_HAND,PEN_POLYGON):
        cv2.fillPoly(mask,[np.asarray(poly,np.int32)],255,lineType=cv2.LINE_AA)
    # Slight dilation preserves anti-aliased skin/pen edges without absorbing text.
    mask=cv2.dilate(mask,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)),iterations=1)
    alpha=cv2.GaussianBlur(mask,(0,0),0.75).astype(np.float32)/255.0
    return np.clip(base.astype(np.float32)*(1-alpha[...,None])+
                   original.astype(np.float32)*alpha[...,None],0,255).astype(np.uint8)

def composite_v2(source: Image.Image) -> Image.Image:
    if source.size != (1024,576):
        raise ValueError(f"Expected 1024x576 image, got {source.size}")
    original=cv2.cvtColor(np.asarray(source.convert("RGB")),cv2.COLOR_RGB2BGR)
    h,w=original.shape[:2]
    out=original.copy()

    # Build a source-image foreground mask first, then project it into the page
    # plane so inpainting never treats the real hands/pen as printed marks.
    source_hand_mask=np.zeros((h,w),np.uint8)
    for poly in (LEFT_HAND,RIGHT_HAND,PEN_POLYGON):
        cv2.fillPoly(source_hand_mask,[np.asarray(poly,np.int32)],255,lineType=cv2.LINE_AA)

    # Paper plane: photographed texture and lighting are retained.
    pw,ph=1000,1250
    H,Hinv=_homography(PAPER_QUAD,pw,ph)
    page=cv2.warpPerspective(original,H,(pw,ph),flags=cv2.INTER_CUBIC,
                             borderMode=cv2.BORDER_REPLICATE)
    protected_page=cv2.warpPerspective(source_hand_mask,H,(pw,ph),flags=cv2.INTER_NEAREST)
    page_new=_draw_form_on_photographed_surface(page,protected_page)
    page_back=cv2.warpPerspective(page_new,Hinv,(w,h),flags=cv2.INTER_CUBIC,
                                  borderMode=cv2.BORDER_REPLICATE)
    pm=_page_mask((w,h),PAPER_QUAD,0.0)[...,None]
    out=np.clip(out.astype(np.float32)*(1-pm)+page_back.astype(np.float32)*pm,0,255).astype(np.uint8)

    # Laptop display: replace only the active display quadrilateral. Replicate
    # edge pixels so no black interpolation fringe appears around the bezel.
    sw,sh=1000,600
    SH,SHinv=_homography(SCREEN_QUAD,sw,sh)
    screen_src=cv2.warpPerspective(original,SH,(sw,sh),flags=cv2.INTER_CUBIC,
                                   borderMode=cv2.BORDER_REPLICATE)
    screen_new=np.asarray(_draw_portal(sw,sh))[:,:,::-1].copy()
    screen_mix=cv2.addWeighted(screen_new,0.94,screen_src,0.06,0)
    screen_back=cv2.warpPerspective(screen_mix,SHinv,(w,h),flags=cv2.INTER_CUBIC,
                                    borderMode=cv2.BORDER_REPLICATE)
    sm=_page_mask((w,h),SCREEN_QUAD,0.0)[...,None]
    out=np.clip(out.astype(np.float32)*(1-sm)+screen_back.astype(np.float32)*sm,0,255).astype(np.uint8)

    # The original fingers and pen sit above the paper, as in the photograph.
    out=_restore_foreground_hands(out,original)
    return Image.fromarray(cv2.cvtColor(out,cv2.COLOR_BGR2RGB))

def composite_file(input_path,output_path):
    source=Image.open(input_path).convert("RGB")
    result=composite_v2(source)
    Path(output_path).parent.mkdir(parents=True,exist_ok=True)
    result.save(output_path,format="PNG",optimize=True)
    return Path(output_path)

if __name__=="__main__":
    import argparse
    ap=argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    args=ap.parse_args()
    print(composite_file(args.input,args.output))

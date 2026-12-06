import cairosvg
S=800
slats="".join(f'<rect x="0" y="{y}" width="800" height="34" fill="#1c1f26"/><rect x="0" y="{y+34}" width="800" height="6" fill="#0b0c10"/>' for y in range(0,800,40))
svg=f'''<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 800 800">
<defs>
 <radialGradient id="glow" cx="50%" cy="18%" r="60%"><stop offset="0" stop-color="#ff2a2a" stop-opacity=".55"/><stop offset="1" stop-color="#ff2a2a" stop-opacity="0"/></radialGradient>
 <radialGradient id="vig" cx="50%" cy="50%" r="55%"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".75"/></radialGradient>
</defs>
<rect width="800" height="800" fill="#0b0c10"/>
{slats}
<rect width="800" height="800" fill="url(#glow)"/>
<!-- emergency light -->
<rect x="350" y="118" width="100" height="26" rx="8" fill="#ff3b3b"/>
<!-- stickman, hands up against shutter -->
<g stroke="#ffffff" stroke-width="22" stroke-linecap="round" stroke-linejoin="round" fill="none">
 <circle cx="400" cy="232" r="62" fill="#ffffff"/>
 <line x1="400" y1="294" x2="400" y2="400"/>
 <polyline points="400,322 320,330 270,290"/>
 <polyline points="400,322 480,330 530,290"/>
 <polyline points="400,400 365,465"/>
 <polyline points="400,400 435,465"/>
</g>
<!-- zombie eyes in the dark -->
<g fill="#7CFF4F">
 <ellipse cx="150" cy="400" rx="16" ry="9"/><ellipse cx="200" cy="400" rx="16" ry="9"/>
 <ellipse cx="600" cy="370" rx="16" ry="9"/><ellipse cx="650" cy="370" rx="16" ry="9"/>
</g>
<!-- scared face -->
<g>
 <ellipse cx="378" cy="222" rx="15" ry="19" fill="#0b0c10"/><ellipse cx="422" cy="222" rx="15" ry="19" fill="#0b0c10"/>
 <circle cx="383" cy="215" r="5.5" fill="#fff"/><circle cx="427" cy="215" r="5.5" fill="#fff"/>
 <path d="M358 196 Q370 186 386 192" stroke="#0b0c10" stroke-width="6" fill="none" stroke-linecap="round"/>
 <path d="M442 196 Q430 186 414 192" stroke="#0b0c10" stroke-width="6" fill="none" stroke-linecap="round"/>
 <ellipse cx="400" cy="262" rx="13" ry="16" fill="#0b0c10"/>
 <ellipse cx="400" cy="268" rx="8" ry="6" fill="#ff5a6e"/>
 <path d="M462 192 Q472 210 466 220 Q456 226 452 214 Q452 204 462 192 Z" fill="#6ec8ff"/>
</g>
<rect width="800" height="800" fill="url(#vig)"/>
<!-- title -->
<text x="400" y="615" text-anchor="middle" font-family="Inter" font-weight="900" font-size="138" fill="#ffffff" letter-spacing="-3">LOCKED</text>
<rect x="285" y="640" width="230" height="86" rx="10" fill="#ff3b3b"/>
<text x="400" y="709" text-anchor="middle" font-family="Inter" font-weight="900" font-size="78" fill="#ffffff">IN</text>
</svg>'''
cairosvg.svg2png(bytestring=svg.encode(),write_to="locked-in-pfp.png",output_width=S,output_height=S)
# circle preview at small size
from PIL import Image, ImageDraw
im=Image.open("locked-in-pfp.png").convert("RGBA")
m=Image.new("L",(S,S),0); ImageDraw.Draw(m).ellipse((0,0,S,S),fill=255)
c=Image.new("RGBA",(S,S),(255,255,255,255)); c.paste(im,(0,0),m)
prev=Image.new("RGB",(S+240,S),"white"); prev.paste(c.convert("RGB"),(0,0))
prev.paste(c.resize((98,98)).convert("RGB"),(S+70,100)); prev.paste(c.resize((40,40)).convert("RGB"),(S+100,260))
prev.save("pfp_preview.png")

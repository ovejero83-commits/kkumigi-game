"""웹 버전 index.html 을 앱(오프라인) 버전으로 바꿔 android/app/src/main/assets 에 넣는다.

사용법 (저장소 맨 위에서):  python3 android/tools/make_app_html.py
- 구글 웹폰트 대신 앱에 넣은 Jua 글꼴(jua.ttf)을 쓴다.
- '다른 폰에 설치'(QR) 버튼을 숨긴다.
- 사진 크게 보기에 '사진첩에 저장' 버튼을 넣는다 (앱의 Android.savePhoto 호출).
- 웹 전용(PWA manifest, service worker) 줄은 원본에 없으므로 그대로 둔다.
"""
import pathlib, sys

root = pathlib.Path(__file__).resolve().parents[2]
src = root / "index.html"
dst = root / "android/app/src/main/assets/index.html"
s = src.read_text(encoding="utf-8")


def sub(old, new, count=1):
    global s
    if s.count(old) < 1:
        sys.exit(f"찾을 수 없음: {old[:60]}")
    s = s.replace(old, new, count)


# PWA 줄 제거 (웹 버전 전용)
for line in ['<link rel="manifest" href="manifest.webmanifest">\n',
             '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n']:
    s = s.replace(line, "")
import re
s = re.sub(r"<script>if\('serviceWorker' in navigator.*?</script>\n?", "", s)

sub('<link rel="preconnect" href="https://fonts.googleapis.com">\n', "")
sub('<link href="https://fonts.googleapis.com/css2?family=Jua&display=swap" rel="stylesheet">',
    "<style>@font-face{font-family:Jua;src:url(jua.ttf) format('truetype');font-display:block}</style>")
sub('<button class="mute" id="qrOpen">', '<button class="mute" id="qrOpen" style="display:none">')
sub('<p class="hint">사진을 꾹 누르면 휴대폰 사진첩에 저장할 수 있어요.</p>',
    '<p class="hint">아래 버튼을 누르면 사진첩에 저장돼요.</p>'
    '<button class="soft go2" id="vSave" style="width:100%;margin:4px 0 10px">사진첩에 저장</button>')

app_js = r"""<script>
(function(){
 var b=document.getElementById('vSave');
 b.onclick=function(){
  var img=document.getElementById('vImg');
  function send(u){try{window.Android.savePhoto(u)}catch(e){}}
  if(img.src.indexOf('data:image/png')===0){send(img.src);return}
  var im=new Image();im.onload=function(){var c=document.createElement('canvas');
   c.width=im.naturalWidth||1200;c.height=im.naturalHeight||900;
   c.getContext('2d').drawImage(im,0,0,c.width,c.height);send(c.toDataURL('image/png'))};
  im.src=img.src;
 };
})();
</script>
</body>"""
sub("</body>", app_js)
dst.parent.mkdir(parents=True, exist_ok=True)
dst.write_text(s, encoding="utf-8")
print("만듦:", dst, len(s), "글자")

# 글꼴: 게임에 나오는 글자만 남겨 크기를 줄인다 (pip install fonttools, Jua-Regular.ttf 필요)
font = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
if font and font.exists():
    import string, subprocess
    chars = set(s) | set(string.printable) | set("0123456789월일시분장개")
    txt = dst.parent.parent / "jua-chars.tmp"
    txt.write_text("".join(sorted(c for c in chars if c.strip())), encoding="utf-8")
    subprocess.run(["pyftsubset", str(font), f"--text-file={txt}", "--layout-features=*",
                    f"--output-file={dst.parent / 'jua.ttf'}"], check=True)
    txt.unlink()
    print("글꼴 다시 만듦: jua.ttf")
else:
    print("글꼴은 그대로 (새 글자가 있으면: python3 android/tools/make_app_html.py Jua-Regular.ttf)")

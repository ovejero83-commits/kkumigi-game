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
    '<p class="hint">\'사진첩에 저장\'을 누르면 휴대폰 사진첩에 들어가요.</p>')
sub('<div class="row"><button class="soft" id="vDel">지우기</button>',
    '<div class="row"><button class="soft go2" id="vSave">사진첩에 저장</button><button class="soft" id="vDel">지우기</button>')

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

/* 共通テストの解説動画。動画の本体は Cloudflare R2 の kyotsu/ に置く（置き場所のアドレスは videos.txt の「置き場所｜」の行） */
(function(){
/* 再生したら、サイトのBGMを止める（BGMの設定はオンのまま残す） */
if(!window.kyotsuVideo){window.kyotsuVideo=true;document.addEventListener('play',function(e){
  if(!e.target.closest||!e.target.closest('.vidf'))return;
  var bg=document.getElementById('sfxBgm');
  if(bg&&bg.classList.contains('on')){bg.click();try{localStorage.setItem('suulab_bgm','1')}catch(x){}}
},true)}
var f=document.querySelector('.vidf[data-v]');if(!f)return;
function ng(){f.className='vidn';f.textContent='動画は準備中か、読みこめませんでした。少し待ってから、もう一度ページを開いてください。'}
fetch('videos.txt',{cache:'no-cache'}).then(function(r){return r.ok?r.text():''}).then(function(t){
  var b=(t.match(/^\uFEFF?置き場所[｜|]\s*(https:\/\/[^\s｜|]+)/m)||[])[1];if(!b)return ng();
  var v=document.createElement('video');v.controls=true;v.playsInline=true;v.preload='metadata';
  v.setAttribute('controlsList','nodownload');v.setAttribute('aria-label',f.getAttribute('data-t')+'の解説動画');
  v.onerror=ng;v.src=b.replace(/\/*$/,'/')+f.getAttribute('data-v')+'#t=0.1';f.appendChild(v);
}).catch(ng);
})();

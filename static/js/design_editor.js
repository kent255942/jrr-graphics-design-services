/* ===== JRR Design Editor v2 — Photoshop-grade JS ===== */
(function(){
"use strict";

var C = window.DE_CONFIG || {};
var PW = C.printW, PH = C.printH, SCALE = Math.min(560/PW, 700/PH, 1);
var DW = Math.round(PW*SCALE), DH = Math.round(PH*SCALE);
var designId = C.designId, orderId = C.orderId, savedJson = C.savedJson, apparel = C.apparel;

var canvas = new fabric.Canvas("de-canvas", {width:DW, height:DH, backgroundColor:"#ffffff", preserveObjectStacking:true, selection:true, controlsAboveOverlay:true});
var activeTool = "move";
var recentColors = ["#000000","#ffffff","#ef4444","#f59e0b","#22c55e","#3b82f6","#8b5cf6","#ec4899"];
var guidelines = [];
var gridVisible = false;
var snapToGrid = false;
var gridSize = 20;
var historyStack = [];
var historyIdx = -1;
var historyLock = false;
var eyedropping = false;

/* ── Swatches ── */
var SWATCHES = [
  "#000000","#434343","#666666","#999999","#b7b7b7","#cccccc","#d9d9d9","#efefef","#f3f3f3","#ffffff",
  "#980000","#ff0000","#ff9900","#ffff00","#00ff00","#00ffff","#4a86e8","#0000ff","#9900ff","#ff00ff",
  "#e6b8af","#f4cccc","#fce5cd","#fff2cc","#d9ead3","#d0e0e3","#c9daf8","#cfe2f3","#d9d2e9","#ead1dc",
  "#dd7e6b","#ea9999","#f9cb9c","#ffe599","#b6d7a8","#a2c4c9","#a4c2f4","#9fc5e8","#b4a7d6","#d5a6bd",
  "#cc4125","#e06666","#f6b26b","#ffd966","#93c47d","#76a5af","#6d9eeb","#6fa8dc","#8e7cc3","#c27ba0",
  "#a61c00","#cc0000","#e69138","#f1c232","#6aa84f","#45818e","#3c78d8","#3d85c6","#674ea7","#a64d79",
  "#85200c","#990000","#b45f06","#bf9000","#38761d","#134f5c","#1155cc","#0b5394","#351c75","#741b47",
  "#5b0f00","#660000","#783f04","#7f6000","#274e13","#0c343d","#1c4587","#073763","#20124d","#4c1130"
];

/* ── Template Outlines (drawn in display coords DW×DH) ── */
var TEMPLATES = {
  "t_shirt_front": function(pw,ph,cx){return [
    {type:"rect",l:cx-pw*.35,t:ph*.08,w:pw*.7,h:ph*.85,rx:8,ry:8},
    {type:"rect",l:cx-pw*.5,t:ph*.12,w:pw*.15,h:ph*.28},
    {type:"rect",l:cx+pw*.35,t:ph*.12,w:pw*.15,h:ph*.28},
  ]},
  "t_shirt_back": function(pw,ph,cx){return [
    {type:"rect",l:cx-pw*.35,t:ph*.08,w:pw*.7,h:ph*.85,rx:8,ry:8},
    {type:"rect",l:cx-pw*.5,t:ph*.12,w:pw*.15,h:ph*.28},
    {type:"rect",l:cx+pw*.35,t:ph*.12,w:pw*.15,h:ph*.28},
  ]},
  "polo_front": function(pw,ph,cx){return [
    {type:"rect",l:cx-pw*.34,t:ph*.08,w:pw*.68,h:ph*.86,rx:6,ry:6},
    {type:"rect",l:cx-pw*.48,t:ph*.12,w:pw*.14,h:ph*.26},
    {type:"rect",l:cx+pw*.34,t:ph*.12,w:pw*.14,h:ph*.26},
    {type:"line",x1:cx,t1:ph*.06,x2:cx,t2:ph*.18},
  ]},
  "polo_back": function(pw,ph,cx){return [
    {type:"rect",l:cx-pw*.34,t:ph*.08,w:pw*.68,h:ph*.86,rx:6,ry:6},
    {type:"rect",l:cx-pw*.48,t:ph*.12,w:pw*.14,h:ph*.26},
    {type:"rect",l:cx+pw*.34,t:ph*.12,w:pw*.14,h:ph*.26},
  ]},
  "hoodie_front": function(pw,ph,cx){return [
    {type:"rect",l:cx-pw*.38,t:ph*.06,w:pw*.76,h:ph*.88,rx:10,ry:10},
    {type:"rect",l:cx-pw*.55,t:ph*.1,w:pw*.17,h:ph*.32},
    {type:"rect",l:cx+pw*.38,t:ph*.1,w:pw*.17,h:ph*.32},
    {type:"ellipse",l:cx-pw*.12,t:ph*.55,rx:pw*.12,ry:ph*.12},
  ]},
  "hoodie_back": function(pw,ph,cx){return [
    {type:"rect",l:cx-pw*.38,t:ph*.06,w:pw*.76,h:ph*.88,rx:10,ry:10},
    {type:"rect",l:cx-pw*.55,t:ph*.1,w:pw*.17,h:ph*.32},
    {type:"rect",l:cx+pw*.38,t:ph*.1,w:pw*.17,h:ph*.32},
  ]},
  "cap_front": function(pw,ph,cx){return [
    {type:"ellipse",l:cx-pw*.3,t:ph*.1,rx:pw*.3,ry:ph*.35},
    {type:"rect",l:cx-pw*.28,t:ph*.42,w:pw*.56,h:ph*.08,rx:4,ry:4},
  ]},
  "tote_front": function(pw,ph,cx){return [
    {type:"rect",l:cx-pw*.35,t:ph*.15,w:pw*.7,h:ph*.75,rx:4,ry:4},
    {type:"path",d:"M "+(cx-pw*.15)+" "+(ph*.15)+" Q "+cx+" "+(ph*.02)+" "+(cx+pw*.15)+" "+(ph*.15)},
  ]},
  "blank": function(){return []},
};

function drawTemplate(type){
  canvas.getObjects().forEach(function(o){ if(o._tpl) canvas.remove(o); });
  if(type==="blank") return;
  var gen = TEMPLATES[type]; if(!gen) return;
  var cx = DW/2, shapes = gen(DW,DH,cx);
  var col = "rgba(0,150,255,0.35)", fill = "rgba(0,0,0,0.06)";
  shapes.forEach(function(s){
    var opts = {fill:fill,stroke:col,strokeWidth:1,selectable:false,evented:false,excludeFromExport:true,_tpl:true};
    var obj;
    if(s.type==="rect") obj = new fabric.Rect(Object.assign(opts,{left:s.l,top:s.t,width:s.w,height:s.h,rx:s.rx||0,ry:s.ry||0}));
    else if(s.type==="ellipse") obj = new fabric.Ellipse(Object.assign(opts,{left:s.l,top:s.t,rx:s.rx,ry:s.ry}));
    else if(s.type==="line") obj = new fabric.Line([s.x1,s.t1,s.x2,s.t2],Object.assign(opts,{fill:null}));
    else if(s.type==="path") obj = new fabric.Path(s.d,Object.assign(opts,{fill:null}));
    if(obj) canvas.add(obj);
  });
  var lbl = new fabric.Text(type.replace(/_/g," ").toUpperCase(),{
    left:DW/2,top:DH/2,fontSize:Math.min(14,Math.round(DW/30)),fill:"rgba(0,150,255,0.15)",fontFamily:"Arial",fontWeight:"bold",
    originX:"center",originY:"center",selectable:false,evented:false,excludeFromExport:true,_tpl:true
  });
  canvas.add(lbl);
}

/* ── History ── */
function saveState(){
  if(historyLock) return;
  historyStack = historyStack.slice(0,historyIdx+1);
  historyStack.push(JSON.stringify(canvas.toJSON()));
  historyIdx = historyStack.length-1;
  if(historyStack.length>100){historyStack.shift();historyIdx--;}
  renderHistory();
}
function restoreState(json,idx){
  historyLock=true;
  canvas.loadFromJSON(json,function(){
    drawTemplate(apparel);
    canvas.renderAll();
    historyLock=false;
    if(idx!==undefined) historyIdx=idx;
    renderLayers();
    renderHistory();
    updateStatus();
  });
}
function undo(){if(historyIdx<=0)return;historyIdx--;restoreState(historyStack[historyIdx],historyIdx);}
function redo(){if(historyIdx>=historyStack.length-1)return;historyIdx++;restoreState(historyStack[historyIdx],historyIdx);}

/* ── Layers Panel ── */
function getUserObjects(){return canvas.getObjects().filter(function(o){return !o._tpl;});}
function renderLayers(){
  var el=document.getElementById("de-layer-list"); if(!el) return;
  var objs=getUserObjects().slice().reverse();
  var sel=canvas.getActiveObject();
  el.innerHTML="";
  objs.forEach(function(obj,i){
    var d=document.createElement("div");
    d.className="de-layer"+(obj===sel?" active":"");
    var icon=obj.type==="i-text"?"fa-font":obj.type==="rect"?"fa-square":obj.type==="circle"?"fa-circle":obj.type==="triangle"?"fa-play":obj.type==="line"?"fa-minus":obj.type==="image"?"fa-image":"fa-shapes";
    var name=obj._layerName||(obj.type==="i-text"?(obj.text||"Text").substring(0,20):obj.type==="image"?"Image":obj.type.charAt(0).toUpperCase()+obj.type.slice(1));
    var vis=obj._hidden?"hidden":"";
    var lock=obj._locked?"locked":"";
    var op=Math.round((obj.opacity||1)*100);
    d.innerHTML='<div class="de-layer-vis '+vis+'" data-idx="'+i+'"><i class="fas fa-eye'+(obj._hidden?'-slash':'')+'"></i></div>'
      +'<div class="de-layer-lock '+lock+'" data-idx="'+i+'"><i class="fas fa-lock'+(obj._locked?'':'-open')+'"></i></div>'
      +'<div class="de-layer-icon"><i class="fas '+icon+'"></i></div>'
      +'<div class="de-layer-name" data-idx="'+i+'">'+name+'</div>'
      +'<div class="de-layer-opacity">'+op+'%</div>';
    d.querySelector(".de-layer-vis").onclick=function(e){e.stopPropagation();toggleVis(obj);};
    d.querySelector(".de-layer-lock").onclick=function(e){e.stopPropagation();toggleLock(obj);};
    d.querySelector(".de-layer-name").ondblclick=function(e){e.stopPropagation();startRename(obj,d);};
    d.onclick=function(){canvas.setActiveObject(obj);canvas.renderAll();renderLayers();};
    el.appendChild(d);
  });
}
function toggleVis(obj){obj._hidden=!obj._hidden;obj.visible=!obj._hidden;canvas.renderAll();renderLayers();}
function toggleLock(obj){obj._locked=!obj._locked;obj.selectable=!obj._locked;obj.evented=!obj._locked;canvas.renderAll();renderLayers();}
function startRename(obj,d){
  var nameEl=d.querySelector(".de-layer-name");
  var inp=document.createElement("input");
  inp.value=obj._layerName||"";
  nameEl.innerHTML="";nameEl.appendChild(inp);inp.focus();inp.select();
  function done(){obj._layerName=inp.value||null;renderLayers();}
  inp.onblur=done;inp.onkeydown=function(e){if(e.key==="Enter")done();if(e.key==="Escape"){inp.value=obj._layerName||"";done();}};
}
function addGroup(){var objs=canvas.getActiveObjects();if(objs.length<2)return;var g=new fabric.Group(objs);canvas.discardActiveObject();objs.forEach(function(o){canvas.remove(o);});canvas.add(g);canvas.setActiveObject(g);saveState();renderLayers();}
function ungroup(){var obj=canvas.getActiveObject();if(!obj||obj.type!=="group")return;var items=obj._objects.slice();canvas.remove(obj);items.forEach(function(o){canvas.add(o);});canvas.renderAll();saveState();renderLayers();}

/* ── Color Panel ── */
function renderSwatches(){
  var el=document.getElementById("de-swatches");if(!el)return;
  el.innerHTML="";
  SWATCHES.concat(recentColors).forEach(function(c){
    var s=document.createElement("div");s.className="de-swatch";s.style.background=c;
    s.onclick=function(){applyColor(c);};el.appendChild(s);
  });
}
function renderRecent(){
  var el=document.getElementById("de-recent-colors");if(!el)return;
  el.innerHTML="";
  recentColors.forEach(function(c){
    var s=document.createElement("div");s.className="de-recent-color";s.style.background=c;
    s.onclick=function(){applyColor(c);};el.appendChild(s);
  });
}
function applyColor(c){
  var obj=canvas.getActiveObject();
  if(!obj)return;
  if(activeTool==="fg"){document.getElementById("de-fg-color").style.background=c;return;}
  obj.set("fill",c);canvas.renderAll();saveState();updateProps();
  if(recentColors.indexOf(c)===-1){recentColors.unshift(c);if(recentColors.length>12)recentColors.pop();renderRecent();}
}
function updateColorPanel(){
  var obj=canvas.getActiveObject();
  var fg=document.getElementById("de-fg-color");
  var hex=document.getElementById("de-hex-input");
  if(obj&&obj.fill){fg.style.background=typeof obj.fill==="string"?obj.fill:"#000000";if(hex)hex.value=rgbToHex(obj.fill);}
}

/* ── Properties Panel ── */
function updateProps(){
  var obj=canvas.getActiveObject();
  var el=document.getElementById("de-props-content");if(!el)return;
  if(!obj){el.innerHTML='<div style="text-align:center;padding:20px;color:rgba(255,255,255,0.2);font-size:11px;">Select an object</div>';return;}
  var isText=obj.type==="i-text"||obj.type==="text";
  var isImage=obj.type==="image";
  var html="";

  html+='<div class="de-prop-section"><div class="de-prop-section-title">Transform</div>';
  html+='<div class="de-prop-row"><label>X</label><input class="de-opt-input" type="number" value="'+Math.round(obj.left)+'" onchange="DE.setProp(\'left\',+this.value)"></div>';
  html+='<div class="de-prop-row"><label>Y</label><input class="de-opt-input" type="number" value="'+Math.round(obj.top)+'" onchange="DE.setProp(\'top\',+this.value)"></div>';
  html+='<div class="de-prop-row"><label>W</label><input class="de-opt-input" type="number" value="'+Math.round((obj.width||0)*(obj.scaleX||1))+'" onchange="DE.setProp(\'width\',+this.value)"></div>';
  html+='<div class="de-prop-row"><label>H</label><input class="de-opt-input" type="number" value="'+Math.round((obj.height||0)*(obj.scaleY||1))+'" onchange="DE.setProp(\'height\',+this.value)"></div>';
  html+='<div class="de-prop-row"><label>Angle</label><input class="de-opt-input" type="number" value="'+Math.round(obj.angle||0)+'" onchange="DE.setProp(\'angle\',+this.value)"></div>';
  html+='</div>';

  html+='<div class="de-prop-section"><div class="de-prop-section-title">Appearance</div>';
  html+='<div class="de-prop-row"><label>Opacity</label><input type="range" min="0" max="100" value="'+Math.round((obj.opacity||1)*100)+'" oninput="DE.setProp(\'opacity\',+this.value/100)"><span style="font-size:10px;color:rgba(255,255,255,0.4);width:28px;text-align:right;">'+Math.round((obj.opacity||1)*100)+'%</span></div>';
  html+='<div class="de-prop-row"><label>Blend</label><select onchange="DE.setBlendMode(this.value)">';
  ["source-over","multiply","screen","overlay","darken","lighten","color-dodge","color-burn","hard-light","soft-light","difference","exclusion","hue","saturation","color","luminosity"].forEach(function(m){
    html+='<option value="'+m+'"'+(obj.globalAlpha!==undefined&&(obj.blendMode||"source-over")===m?" selected":"")+'>'+m.replace(/-/g," ")+'</option>';
  });
  html+='</select></div></div>';

  if(!isText&&!isImage){
    html+='<div class="de-prop-section"><div class="de-prop-section-title">Fill & Stroke</div>';
    html+='<div class="de-prop-row"><label>Fill</label><input type="color" class="de-opt-color" value="'+rgbToHex(obj.fill||'#3b82f6')+'" onchange="DE.setProp(\'fill\',this.value)"></div>';
    html+='<div class="de-prop-row"><label>Stroke</label><input type="color" class="de-opt-color" value="'+rgbToHex(obj.stroke||'#000000')+'" onchange="DE.setProp(\'stroke\',this.value)"></div>';
    html+='<div class="de-prop-row"><label>Width</label><input class="de-opt-input" type="number" min="0" max="50" value="'+(obj.strokeWidth||0)+'" onchange="DE.setProp(\'strokeWidth\',+this.value)"></div>';
    html+='</div>';
  }

  if(isText){
    html+='<div class="de-prop-section"><div class="de-prop-section-title">Text</div>';
    html+='<div class="de-prop-row"><label>Font</label><select onchange="DE.setProp(\'fontFamily\',this.value)">';
    ["Arial","Times New Roman","Courier New","Georgia","Verdana","Impact","Trebuchet MS","Comic Sans MS","Roboto","Open Sans","Montserrat","Oswald","Bebas Neue","Pacifico","Lobster","Righteous","Permanent Marker","Press Start 2P"].forEach(function(f){
      html+='<option value="'+f+'"'+(obj.fontFamily===f?" selected":"")+'>'+f+'</option>';
    });
    html+='</select></div>';
    html+='<div class="de-prop-row"><label>Size</label><input class="de-opt-input" type="number" min="6" max="500" value="'+(obj.fontSize||24)+'" onchange="DE.setProp(\'fontSize\',+this.value)"></div>';
    html+='<div class="de-prop-row"><label>Line H</label><input class="de-opt-input" type="number" min="0.5" max="5" step="0.1" value="'+(obj.lineHeight||1.16)+'" onchange="DE.setProp(\'lineHeight\',+this.value)"></div>';
    html+='<div class="de-prop-row"><label>Char Sp</label><input class="de-opt-input" type="number" min="-200" max="500" value="'+(obj.charSpacing||0)+'" onchange="DE.setProp(\'charSpacing\',+this.value)"></div>';
    html+='<div class="de-prop-row"><label>Align</label><div class="de-align-grid">';
    ["left","center","right","justify"].forEach(function(a){
      html+='<button class="de-align-btn'+(obj.textAlign===a?" active":"")+'" onclick="DE.setProp(\'textAlign\',\''+a+'\')" title="'+a+'"><i class="fas fa-align-'+a+'"></i></button>';
    });
    html+='</div></div>';
    html+='<div class="de-prop-row"><label>Fill</label><input type="color" class="de-opt-color" value="'+rgbToHex(obj.fill||'#000000')+'" onchange="DE.setProp(\'fill\',this.value)"></div>';
    html+='<div class="de-prop-row"><label>Stroke</label><input type="color" class="de-opt-color" value="'+rgbToHex(obj.stroke||'#000000')+'" onchange="DE.setProp(\'stroke\',this.value)"></div>';
    html+='<div class="de-prop-row"><label>S.Width</label><input class="de-opt-input" type="number" min="0" max="20" value="'+(obj.strokeWidth||0)+'" onchange="DE.setProp(\'strokeWidth\',+this.value)"></div>';
    html+='</div>';
  }

  if(isImage){
    html+='<div class="de-prop-section"><div class="de-prop-section-title">Image Filters</div>';
    var filters = obj.filters || [];
    html+='<div class="de-prop-row"><label>Bright</label><input type="range" min="-1" max="1" step="0.05" value="'+(getFilterVal(obj,"Brightness")||0)+'" oninput="DE.setImgFilter(\'Brightness\',{brightness:+this.value})"></div>';
    html+='<div class="de-prop-row"><label>Contrast</label><input type="range" min="-1" max="1" step="0.05" value="'+(getFilterVal(obj,"Contrast")||0)+'" oninput="DE.setImgFilter(\'Contrast\',{contrast:+this.value})"></div>';
    html+='<div class="de-prop-row"><label>Saturation</label><input type="range" min="-1" max="1" step="0.05" value="'+(getFilterVal(obj,"Saturation")||0)+'" oninput="DE.setImgFilter(\'Saturation\',{saturation:+this.value})"></div>';
    html+='<div class="de-prop-row"><label>Blur</label><input type="range" min="0" max="1" step="0.05" value="'+(getFilterVal(obj,"Blur")||0)+'" oninput="DE.setImgFilter(\'Blur\',{blur:+this.value})"></div>';
    html+='<div class="de-prop-row"><label></label><div class="de-align-grid">';
    html+='<button class="de-align-btn" onclick="DE.imgFilter(\'Grayscale\')" title="Grayscale">BW</button>';
    html+='<button class="de-align-btn" onclick="DE.imgFilter(\'Invert\')" title="Invert">INV</button>';
    html+='<button class="de-align-btn" onclick="DE.imgFilter(\'Sepia\')" title="Sepia">SEP</button>';
    html+='<button class="de-align-btn" onclick="DE.imgFilter(\'RemoveWhite\')" title="Remove White">REW</button>';
    html+='</div></div></div>';
  }

  html+='<div class="de-prop-section"><div class="de-prop-section-title">Effects</div>';
  html+='<div class="de-prop-row"><label>Shadow</label><input type="checkbox" '+(obj.shadow?"checked":"")+' onchange="DE.toggleShadow(this.checked)"></div>';
  if(obj.shadow){
    html+='<div class="de-prop-row"><label>Color</label><input type="color" class="de-opt-color" value="'+rgbToHex(typeof obj.shadow==="object"?obj.shadow.color:"#000000")+'" onchange="DE.setShadowColor(this.value)"></div>';
    html+='<div class="de-prop-row"><label>Offset X</label><input class="de-opt-input" type="number" value="'+(typeof obj.shadow==="object"?obj.shadow.offsetX:0)+'" onchange="DE.setShadowOffset(+this.value,null)"></div>';
    html+='<div class="de-prop-row"><label>Offset Y</label><input class="de-opt-input" type="number" value="'+(typeof obj.shadow==="object"?obj.shadow.offsetY:0)+'" onchange="DE.setShadowOffset(null,+this.value)"></div>';
    html+='<div class="de-prop-row"><label>Blur</label><input type="range" min="0" max="50" value="'+(typeof obj.shadow==="object"?obj.shadow.blur:0)+'" oninput="DE.setShadowBlur(+this.value)"></div>';
  }
  html+='</div>';

  html+='<div class="de-prop-section"><div class="de-prop-section-title">Align</div>';
  html+='<div class="de-align-grid">';
  html+='<button class="de-align-btn" onclick="DE.alignObj(\'left\')" title="Align Left"><i class="fas fa-align-left"></i></button>';
  html+='<button class="de-align-btn" onclick="DE.alignObj(\'centerH\')" title="Align Center H"><i class="fas fa-arrows-alt-h"></i></button>';
  html+='<button class="de-align-btn" onclick="DE.alignObj(\'right\')" title="Align Right"><i class="fas fa-align-right"></i></button>';
  html+='<button class="de-align-btn" onclick="DE.alignObj(\'top\')" title="Align Top"><i class="fas fa-align-left fa-rotate-90"></i></button>';
  html+='<button class="de-align-btn" onclick="DE.alignObj(\'centerV\')" title="Align Center V"><i class="fas fa-arrows-alt-v"></i></button>';
  html+='<button class="de-align-btn" onclick="DE.alignObj(\'bottom\')" title="Align Bottom"><i class="fas fa-align-right fa-rotate-90"></i></button>';
  html+='</div></div>';

  el.innerHTML=html;
}

function getFilterVal(obj,name){if(!obj.filters)return 0;var f=obj.filters.find(function(x){return x.type===name;});return f?(f[name.toLowerCase()]||Object.values(f)[1]||0):0;}
function rgbToHex(c){if(!c||c.charAt(0)==="#")return c||"#000000";var m=c.match(/\d+/g);if(!m)return"#000000";return"#"+m.slice(0,3).map(function(n){return("0"+parseInt(n).toString(16)).slice(-2);}).join("");}

/* ── History Panel ── */
function renderHistory(){
  var el=document.getElementById("de-history-list");if(!el)return;
  el.innerHTML="";
  historyStack.forEach(function(s,i){
    var d=document.createElement("div");
    d.className="de-history-item"+(i===historyIdx?" active":"")+(i>historyIdx?" future":"");
    var label=i===0?"Canvas Created":"Action "+(i+1);
    d.innerHTML='<i class="fas fa-'+(i===historyIdx?"dot-circle":"circle")+'"></i>'+label;
    d.onclick=function(){historyIdx=i;restoreState(historyStack[i],i);};
    el.appendChild(d);
  });
  el.scrollTop=el.scrollHeight;
}

/* ── Eyedropper ── */
function pickColor(e){
  if(!eyedropping)return;
  var rect=canvas.upperCanvasEl.getBoundingClientRect();
  var x=e.clientX-rect.left, y=e.clientY-rect.top;
  var ctx=canvas.getContext("2d");
  var pixel=ctx.getImageData(x*canvas.getRetinaScaling(),y*canvas.getRetinaScaling(),1,1).data;
  var hex="#"+((1<<24)+(pixel[0]<<16)+(pixel[1]<<8)+pixel[2]).toString(16).slice(1);
  document.getElementById("de-fg-color").style.background=hex;
  document.getElementById("de-hex-input").value=hex;
  eyedropping=false;
  document.body.classList.remove("de-eyedropper-active");
}

/* ── Keyboard Shortcuts ── */
document.addEventListener("keydown",function(e){
  if(e.target.tagName==="INPUT"||e.target.tagName==="TEXTAREA"||e.target.tagName==="SELECT")return;
  var ctrl=e.ctrlKey||e.metaKey;
  if(ctrl&&e.key==="s"){e.preventDefault();DE.save();return;}
  if(ctrl&&e.key==="z"&&!e.shiftKey){e.preventDefault();undo();return;}
  if(ctrl&&(e.key==="y"||(e.key==="z"&&e.shiftKey))){e.preventDefault();redo();return;}
  if(ctrl&&e.key==="j"){e.preventDefault();DE.duplicate();return;}
  if(ctrl&&e.key==="g"){e.preventDefault();addGroup();return;}
  if(ctrl&&e.key==="l"){e.preventDefault();ungroup();return;}
  if(ctrl&&e.key==="a"){e.preventDefault();canvas.discardActiveObject();var sel=new fabric.ActiveSelection(getUserObjects(),{canvas:canvas});canvas.setActiveObject(sel);canvas.renderAll();return;}
  if(e.key==="Delete"||e.key==="Backspace"){if(canvas.getActiveObject()&&!canvas.getActiveObject().isEditing)DE.deleteSelected();return;}
  if(e.key==="v"||e.key==="V"){setTool("move");return;}
  if(e.key==="t"||e.key==="T"){setTool("text");return;}
  if(e.key==="u"||e.key==="U"){setTool("rect");return;}
  if(e.key==="i"||e.key==="I"){setTool("eyedropper");return;}
  if(e.key==="z"||e.key==="Z"){setTool("zoom");return;}
  if(e.key==="h"||e.key==="H"){setTool("hand");return;}
  if(e.key==="+"||e.key==="="){DE.zoomIn();return;}
  if(e.key=="-"||e.key==="_"){DE.zoomOut();return;}
  if(e.key==="0"){DE.zoomFit();return;}
  if(e.key==="g"||e.key==="G"){if(!ctrl){toggleGrid();return;}}
  if(e.key==="r"||e.key==="R"){toggleRulers();return;}
  var n=+e.key;if(n>=1&&n<=9){setTool(["move","text","rect","circle","triangle","line","eyedropper","zoom","hand"][n-1]);}
});

function setTool(t){
  activeTool=t;
  document.querySelectorAll(".de-tool").forEach(function(b){b.classList.toggle("active",b.dataset.tool===t);});
  canvas.isDrawingMode=false;
  canvas.selection=(t==="move");
  canvas.defaultCursor=(t==="hand"?"grab":t==="eyedropper"?"crosshair":t==="zoom"?"zoom-in":t==="text"?"text":t==="rect"||t==="circle"||t==="triangle"||t==="line"?"crosshair":"default");
  canvas.hoverCursor=canvas.defaultCursor;
  if(t==="eyedropper"){
    eyedropping=true;
    document.body.classList.add("de-eyedropper-active");
  }
  updateOptionsBar();
}

/* ── Canvas click to add shapes ── */
canvas.on("mouse:down",function(opt){
  if(eyedropping){pickColor(opt.e);return;}
  var t=activeTool;
  if(t!=="text"&&t!=="rect"&&t!=="circle"&&t!=="triangle"&&t!=="line")return;
  var pointer=canvas.getPointer(opt.e);
  var x=pointer.x, y=pointer.y;
  var obj;
  if(t==="text"){
    obj=new fabric.IText("Text",{left:x,top:y,fontSize:24,fill:"#000000",fontFamily:"Arial",originX:"center",originY:"center"});
  }else if(t==="rect"){
    obj=new fabric.Rect({left:x-60,top:y-45,width:120,height:90,fill:"#3b82f6",stroke:"#1d4ed8",strokeWidth:2});
  }else if(t==="circle"){
    obj=new fabric.Circle({left:x-50,top:y-50,radius:50,fill:"#ef4444",stroke:"#b91c1c",strokeWidth:2});
  }else if(t==="triangle"){
    obj=new fabric.Triangle({left:x-50,top:y-45,width:100,height:90,fill:"#22c55e",stroke:"#15803d",strokeWidth:2});
  }else if(t==="line"){
    obj=new fabric.Line([x-100,y,x+100,y],{stroke:"#000000",strokeWidth:3});
  }
  if(obj){
    canvas.add(obj);canvas.setActiveObject(obj);saveState();renderLayers();updateProps();
  }
});

/* ── Options Bar ── */
function updateOptionsBar(){
  var bar=document.getElementById("de-options-content");
  if(!bar)return;
  var obj=canvas.getActiveObject();
  var html="";
  if(obj){
    html+='<div class="de-opt-group"><span class="de-opt-label">X</span><input class="de-opt-input" type="number" value="'+Math.round(obj.left)+'" onchange="DE.setProp(\'left\',+this.value)"></div>';
    html+='<div class="de-opt-group"><span class="de-opt-label">Y</span><input class="de-opt-input" type="number" value="'+Math.round(obj.top)+'" onchange="DE.setProp(\'top\',+this.value)"></div>';
    html+='<div class="de-opt-sep"></div>';
    html+='<div class="de-opt-group"><span class="de-opt-label">W</span><input class="de-opt-input" type="number" value="'+Math.round((obj.width||0)*(obj.scaleX||1))+'" onchange="DE.setProp(\'width\',+this.value)"></div>';
    html+='<div class="de-opt-group"><span class="de-opt-label">H</span><input class="de-opt-input" type="number" value="'+Math.round((obj.height||0)*(obj.scaleY||1))+'" onchange="DE.setProp(\'height\',+this.value)"></div>';
    html+='<div class="de-opt-sep"></div>';
    html+='<div class="de-opt-group"><span class="de-opt-label">Opacity</span><input class="de-opt-input" type="number" min="0" max="100" value="'+Math.round((obj.opacity||1)*100)+'" onchange="DE.setProp(\'opacity\',+this.value/100)"></div>';
    html+='<div class="de-opt-sep"></div>';
    html+='<div class="de-opt-group"><span class="de-opt-label">Angle</span><input class="de-opt-input" type="number" value="'+Math.round(obj.angle||0)+'" onchange="DE.setProp(\'angle\',+this.value)"></div>';
  } else {
    html='<div class="de-opt-group"><span class="de-opt-label" style="color:rgba(255,255,255,0.2);">'+activeTool.charAt(0).toUpperCase()+activeTool.slice(1)+' Tool — '+PW+'×'+PH+' px @ 300 DPI ('+Math.round(PW/300*10)/10+'" × '+Math.round(PH/300*10)/10+'")</span></div>';
  }
  bar.innerHTML=html;
}

/* ── Grid / Rulers / Guides ── */
function toggleGrid(){
  gridVisible=!gridVisible;
  snapToGrid=gridVisible;
  var el=document.getElementById("de-grid-overlay");
  if(el)el.classList.toggle("show",gridVisible);
  document.getElementById("de-grid-btn")&&document.getElementById("de-grid-btn").classList.toggle("active",gridVisible);
}
function toggleRulers(){
  var h=document.getElementById("de-ruler-h-wrap");
  var v=document.getElementById("de-ruler-v-wrap");
  if(h){var show=h.style.display==="none";h.style.display=show?"":"none";v.style.display=show?"":"none";}
}

function snap(val){return snapToGrid?Math.round(val/gridSize)*gridSize:val;}

/* ── Status Bar ── */
function updateStatus(){
  var c=document.getElementById("de-zoom-label");if(c)c.textContent=Math.round(canvas.getZoom()*100)+"%";
  var o=document.getElementById("de-obj-count");if(o)o.textContent=getUserObjects().length+" objects";
  var s=document.getElementById("de-print-size");if(s)s.textContent=PW+" × "+PH+" px (300 DPI)";
}

/* ── Public API ── */
window.DE = {
  save: function(){
    var json=JSON.stringify(canvas.toJSON());
    var fd=new FormData();
    fd.append("canvas_json",json);fd.append("design_id",designId);
    fd.append("title",document.title);fd.append("apparel_template",apparel);
    fetch("/graphic/design/"+orderId+"/save/",{method:"POST",headers:{"X-CSRFToken":getCSRF()},body:fd})
    .then(function(r){return r.json();}).then(function(d){if(d.ok){designId=d.design_id;toast("Design saved");}});
  },
  exportPNG: function(){
    var bg=canvas.backgroundColor;canvas.backgroundColor=null;
    canvas.getObjects().forEach(function(o){if(o._tpl){o._wasVis=o.visible;o.visible=false;}});
    canvas.renderAll();
    var url=canvas.toDataURL({format:"png",multiplier:PW/DW});
    canvas.getObjects().forEach(function(o){if(o._tpl&&o._wasVis!==undefined){o.visible=o._wasVis;}});
    canvas.backgroundColor=bg;canvas.renderAll();
    var fd=new FormData();
    fd.append("image_data",url);fd.append("design_id",designId);
    fd.append("title",document.title);fd.append("apparel_template",apparel);
    fetch("/graphic/design/"+orderId+"/export/",{method:"POST",headers:{"X-CSRFToken":getCSRF()},body:fd})
    .then(function(r){return r.json();}).then(function(d){
      if(d.ok){toast("Exported for sublimation!");var a=document.createElement("a");a.href=d.file_url;a.download="sublimation_"+orderId+".png";a.click();}
    });
  },
  setProp: function(k,v){
    var obj=canvas.getActiveObject();if(!obj)return;
    obj.set(k,v);canvas.renderAll();updateProps();updateOptionsBar();
    if(k==="left"||k==="top")saveState();
  },
  setBlendMode: function(m){var obj=canvas.getActiveObject();if(obj){obj.set("blendMode",m);canvas.renderAll();saveState();}},
  setImgFilter: function(type,opts){
    var obj=canvas.getActiveObject();if(!obj||obj.type!=="image")return;
    if(!obj.filters)obj.filters=[];
    var existing=obj.filters.findIndex(function(f){return f.type===type;});
    if(existing>=0)obj.filters.splice(existing,1);
    var f=new fabric.Image.filters[type](opts);
    obj.filters.push(f);obj.applyFilters();canvas.renderAll();
  },
  imgFilter: function(type){
    var obj=canvas.getActiveObject();if(!obj||obj.type!=="image")return;
    if(!obj.filters)obj.filters=[];
    var existing=obj.filters.findIndex(function(f){return f.type===type;});
    if(existing>=0){obj.filters.splice(existing,1);}
    else{obj.filters.push(new fabric.Image.filters[type]());}
    obj.applyFilters();canvas.renderAll();saveState();updateProps();
  },
  toggleShadow: function(on){
    var obj=canvas.getActiveObject();if(!obj)return;
    if(on)obj.set("shadow",new fabric.Shadow({color:"rgba(0,0,0,0.4)",blur:10,offsetX:4,offsetY:4}));
    else obj.set("shadow",null);
    canvas.renderAll();saveState();updateProps();
  },
  setShadowColor: function(c){var obj=canvas.getActiveObject();if(obj&&obj.shadow){obj.shadow.set("color",c);canvas.renderAll();saveState();}},
  setShadowOffset: function(x,y){var obj=canvas.getActiveObject();if(obj&&obj.shadow){if(x!==null)obj.shadow.set("offsetX",x);if(y!==null)obj.shadow.set("offsetY",y);canvas.renderAll();saveState();}},
  setShadowBlur: function(v){var obj=canvas.getActiveObject();if(obj&&obj.shadow){obj.shadow.set("blur",v);canvas.renderAll();}},
  alignObj: function(a){
    var obj=canvas.getActiveObject();if(!obj)return;
    if(a==="left")obj.set("left",0);
    else if(a==="right")obj.set("left",DW-obj.getScaledWidth());
    else if(a==="centerH")obj.set("left",(DW-obj.getScaledWidth())/2);
    else if(a==="top")obj.set("top",0);
    else if(a==="bottom")obj.set("top",DH-obj.getScaledHeight());
    else if(a==="centerV")obj.set("top",(DH-obj.getScaledHeight())/2);
    obj.setCoords();canvas.renderAll();saveState();updateProps();updateOptionsBar();
  },
  addText: function(){
    var t=new fabric.IText("Design Text",{left:DW/2,top:DH/2,fontSize:24,fill:"#000000",fontFamily:"Arial",originX:"center",originY:"center"});
    canvas.add(t);canvas.setActiveObject(t);saveState();renderLayers();updateProps();setTool("move");
  },
  addRect: function(){
    var r=new fabric.Rect({left:DW/2-60,top:DH/2-45,width:120,height:90,fill:"#3b82f6",stroke:"#1d4ed8",strokeWidth:2});
    canvas.add(r);canvas.setActiveObject(r);saveState();renderLayers();updateProps();setTool("move");
  },
  addCircle: function(){
    var c=new fabric.Circle({left:DW/2-50,top:DH/2-50,radius:50,fill:"#ef4444",stroke:"#b91c1c",strokeWidth:2});
    canvas.add(c);canvas.setActiveObject(c);saveState();renderLayers();updateProps();setTool("move");
  },
  addTriangle: function(){
    var t=new fabric.Triangle({left:DW/2-50,top:DH/2-45,width:100,height:90,fill:"#22c55e",stroke:"#15803d",strokeWidth:2});
    canvas.add(t);canvas.setActiveObject(t);saveState();renderLayers();updateProps();setTool("move");
  },
  addLine: function(){
    var l=new fabric.Line([DW/2-100,DH/2,DW/2+100,DH/2],{stroke:"#000000",strokeWidth:3});
    canvas.add(l);canvas.setActiveObject(l);saveState();renderLayers();setTool("move");
  },
  duplicate: function(){
    var obj=canvas.getActiveObject();if(!obj||obj._tpl)return;
    obj.clone(function(cloned){cloned.set({left:obj.left+20,top:obj.top+20});canvas.add(cloned);canvas.setActiveObject(cloned);canvas.renderAll();saveState();renderLayers();});
  },
  deleteSelected: function(){
    var objs=canvas.getActiveObjects();if(!objs.length)return;
    objs.forEach(function(o){if(!o._tpl)canvas.remove(o);});
    canvas.discardActiveObject();canvas.renderAll();saveState();renderLayers();updateProps();updateOptionsBar();
  },
  bringForward: function(){var o=canvas.getActiveObject();if(o&&!o._tpl){canvas.bringForward(o);canvas.renderAll();saveState();renderLayers();}},
  sendBackward: function(){var o=canvas.getActiveObject();if(o&&!o._tpl){canvas.sendBackwards(o);canvas.renderAll();saveState();renderLayers();}},
  zoomIn: function(){canvas.setZoom(canvas.getZoom()*1.15);canvas.renderAll();updateStatus();},
  zoomOut: function(){canvas.setZoom(canvas.getZoom()/1.15);canvas.renderAll();updateStatus();},
  zoomFit: function(){canvas.setZoom(1);canvas.setViewportTransform([1,0,0,1,0,0]);canvas.renderAll();updateStatus();},
  changeTemplate: function(type){
    apparel=type;
    var sizes={"t_shirt_front":[2400,3200],"t_shirt_back":[2400,3200],"polo_front":[2400,3200],"polo_back":[2400,3200],"hoodie_front":[2400,3200],"hoodie_back":[2400,3200],"cap_front":[2400,1200],"tote_front":[2400,2400],"blank":[2400,3200]};
    var s=sizes[type]||[2400,3200];PW=s[0];PH=s[1];
    SCALE=Math.min(560/PW,700/PH,1);DW=Math.round(PW*SCALE);DH=Math.round(PH*SCALE);
    canvas.setWidth(DW);canvas.setHeight(DH);
    drawTemplate(type);canvas.renderAll();saveState();
    var el=document.getElementById("de-print-size");if(el)el.textContent=PW+" × "+PH+" px (300 DPI)";
    updateStatus();
  },
  loadRef: function(url,name){
    fabric.Image.fromURL(url,function(img){
      var maxW=DW*0.8,s=maxW/img.width;if(s>1)s=1;
      img.set({left:DW/2,top:DH/2,originX:"center",originY:"center",scaleX:s,scaleY:s});
      canvas.add(img);canvas.setActiveObject(img);canvas.renderAll();saveState();renderLayers();updateProps();
    },{crossOrigin:"anonymous"});
  },
  undo: undo, redo: redo,
  toggleGrid: toggleGrid,
};

function getCSRF(){var m=document.cookie.match(/csrftoken=([^;]+)/);return m?m[1]:"";}
function toast(msg){var t=document.createElement("div");t.className="de-toast";t.textContent=msg;document.body.appendChild(t);setTimeout(function(){t.classList.add("show");},10);setTimeout(function(){t.classList.remove("show");setTimeout(function(){t.remove();},300);},2200);}

/* ── Canvas Events ── */
canvas.on("selection:created",function(){updateProps();updateOptionsBar();renderLayers();updateColorPanel();});
canvas.on("selection:updated",function(){updateProps();updateOptionsBar();renderLayers();updateColorPanel();});
canvas.on("selection:cleared",function(){updateProps();updateOptionsBar();renderLayers();updateColorPanel();});
canvas.on("object:modified",function(){saveState();updateProps();updateOptionsBar();renderLayers();});
canvas.on("mouse:move",function(opt){if(eyedropping)pickColor(opt.e);});

/* ── Init ── */
function init(){
  drawTemplate(apparel);
  if(savedJson){
    canvas.loadFromJSON(savedJson,function(){
      drawTemplate(apparel);canvas.renderAll();saveState();renderLayers();updateProps();updateOptionsBar();updateColorPanel();
    });
  } else {
    saveState();renderLayers();updateProps();updateOptionsBar();updateColorPanel();
  }
  renderSwatches();renderRecent();updateStatus();
  setTool("move");
}

init();

})();

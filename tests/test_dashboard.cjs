// Test the generated dashboard's JavaScript logic without browser dependencies.
// A minimal DOM double verifies controls and output, not visual layout.
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict"),path=require("node:path");
const html=fs.readFileSync(path.join(__dirname,"..","dashboard.html"),"utf8");
const [_,dataset,code]=html.match(/<script type="application\/json" id="dataset">([\s\S]*?)<\/script>\s*<script>([\s\S]*?)<\/script>/);
const data=JSON.parse(dataset);
const elements={};const listeners={};const downloads=[];
class El {
 constructor(id){this.id=id;this._html="";this.value="";this.textContent="";this.clientWidth=420;this.dataset={};}
 set innerHTML(v){this._html=v;if(["year","reporter","product"].includes(this.id)){const m=v.match(/<option value="([^"]*)"/);this.value=m?m[1]:"";}}
 get innerHTML(){return this._html}
 addEventListener(event,fn){listeners[this.id+":"+event]=fn}
 querySelectorAll(){return [...this._html.matchAll(/data-key="([^"]+)"/g)].map(m=>{const b=new El("button:"+m[1]);b.dataset.key=m[1];return b})}
 insertAdjacentHTML(_,v){this._html+=v}
 getContext(){return new Proxy({}, {get:(o,k)=>o[k]||(()=>{}),set:(o,k,v)=>(o[k]=v,true)})}
 click(){if(this.download)downloads.push(this.download);else listeners[this.id+":click"]?.()}
}
const $=id=>elements[id]??(elements[id]=new El(id));
$("dataset").textContent=dataset;$("shock").value="30";$("sort").value="exposure_score";
const ctx={document:{getElementById:$,createElement:()=>new El("anchor")},window:{devicePixelRatio:1,addEventListener:()=>{}},
   Intl,console,URL,Blob,Set,Map,Math,Number,JSON,String};
vm.createContext(ctx);vm.runInContext(code,ctx);
const count=()=>($("results").innerHTML.match(/<tr class=/g)||[]).length;
assert.equal(count(),12);
assert.equal($("k-quality").textContent,"12 / 12");
assert.notEqual($("k-score").textContent,"—");
$("reporter").value="DEU";listeners["reporter:change"]();assert.equal(count(),3);
$("product").value="8542";listeners["product:change"]();assert.equal(count(),1);
const old=$("k-stress").textContent;$("shock").value=60;listeners["shock:input"]();assert.notEqual($("k-stress").textContent,old);assert.equal($("shock-pct").textContent,"60%");
listeners["export:click"]();assert.equal(downloads[0],"tradepulse-filtered.csv");
$("year").value="2020";listeners["year:change"]();assert.equal($("k-score").textContent,"—");
listeners["reset:click"]();assert.equal(count(),12);
const buttons=$("results").querySelectorAll("button");listeners[buttons[1].id+":click"]();assert.match($("results").innerHTML,/class="selected"/);
console.log("PASS: generated data, filters, scenario slider, export initiation, first-year score suppression, reset and drilldown (DOM-double test)");

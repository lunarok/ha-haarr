var I=globalThis,H=I.ShadowRoot&&(I.ShadyCSS===void 0||I.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,j=Symbol(),oe=new WeakMap,S=class{constructor(e,t,s){if(this._$cssResult$=!0,s!==j)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=e,this.t=t}get styleSheet(){let e=this.o,t=this.t;if(H&&e===void 0){let s=t!==void 0&&t.length===1;s&&(e=oe.get(t)),e===void 0&&((this.o=e=new CSSStyleSheet).replaceSync(this.cssText),s&&oe.set(t,e))}return e}toString(){return this.cssText}},ae=n=>new S(typeof n=="string"?n:n+"",void 0,j),z=(n,...e)=>{let t=n.length===1?n[0]:e.reduce((s,i,r)=>s+(o=>{if(o._$cssResult$===!0)return o.cssText;if(typeof o=="number")return o;throw Error("Value passed to 'css' function must be a 'css' function result: "+o+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+n[r+1],n[0]);return new S(t,n,j)},le=(n,e)=>{if(H)n.adoptedStyleSheets=e.map(t=>t instanceof CSSStyleSheet?t:t.styleSheet);else for(let t of e){let s=document.createElement("style"),i=I.litNonce;i!==void 0&&s.setAttribute("nonce",i),s.textContent=t.cssText,n.appendChild(s)}},q=H?n=>n:n=>n instanceof CSSStyleSheet?(e=>{let t="";for(let s of e.cssRules)t+=s.cssText;return ae(t)})(n):n;var{is:Ne,defineProperty:De,getOwnPropertyDescriptor:Ie,getOwnPropertyNames:He,getOwnPropertySymbols:Me,getPrototypeOf:Ue}=Object,M=globalThis,de=M.trustedTypes,Oe=de?de.emptyScript:"",Le=M.reactiveElementPolyfillSupport,E=(n,e)=>n,K={toAttribute(n,e){switch(e){case Boolean:n=n?Oe:null;break;case Object:case Array:n=n==null?n:JSON.stringify(n)}return n},fromAttribute(n,e){let t=n;switch(e){case Boolean:t=n!==null;break;case Number:t=n===null?null:Number(n);break;case Object:case Array:try{t=JSON.parse(n)}catch{t=null}}return t}},he=(n,e)=>!Ne(n,e),ce={attribute:!0,type:String,converter:K,reflect:!1,useDefault:!1,hasChanged:he};Symbol.metadata??=Symbol("metadata"),M.litPropertyMetadata??=new WeakMap;var g=class extends HTMLElement{static addInitializer(e){this._$Ei(),(this.l??=[]).push(e)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(e,t=ce){if(t.state&&(t.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(e)&&((t=Object.create(t)).wrapped=!0),this.elementProperties.set(e,t),!t.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(e,s,t);i!==void 0&&De(this.prototype,e,i)}}static getPropertyDescriptor(e,t,s){let{get:i,set:r}=Ie(this.prototype,e)??{get(){return this[t]},set(o){this[t]=o}};return{get:i,set(o){let c=i?.call(this);r?.call(this,o),this.requestUpdate(e,c,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(e){return this.elementProperties.get(e)??ce}static _$Ei(){if(this.hasOwnProperty(E("elementProperties")))return;let e=Ue(this);e.finalize(),e.l!==void 0&&(this.l=[...e.l]),this.elementProperties=new Map(e.elementProperties)}static finalize(){if(this.hasOwnProperty(E("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(E("properties"))){let t=this.properties,s=[...He(t),...Me(t)];for(let i of s)this.createProperty(i,t[i])}let e=this[Symbol.metadata];if(e!==null){let t=litPropertyMetadata.get(e);if(t!==void 0)for(let[s,i]of t)this.elementProperties.set(s,i)}this._$Eh=new Map;for(let[t,s]of this.elementProperties){let i=this._$Eu(t,s);i!==void 0&&this._$Eh.set(i,t)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(e){let t=[];if(Array.isArray(e)){let s=new Set(e.flat(1/0).reverse());for(let i of s)t.unshift(q(i))}else e!==void 0&&t.push(q(e));return t}static _$Eu(e,t){let s=t.attribute;return s===!1?void 0:typeof s=="string"?s:typeof e=="string"?e.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(e=>this.enableUpdating=e),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(e=>e(this))}addController(e){(this._$EO??=new Set).add(e),this.renderRoot!==void 0&&this.isConnected&&e.hostConnected?.()}removeController(e){this._$EO?.delete(e)}_$E_(){let e=new Map,t=this.constructor.elementProperties;for(let s of t.keys())this.hasOwnProperty(s)&&(e.set(s,this[s]),delete this[s]);e.size>0&&(this._$Ep=e)}createRenderRoot(){let e=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return le(e,this.constructor.elementStyles),e}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(e=>e.hostConnected?.())}enableUpdating(e){}disconnectedCallback(){this._$EO?.forEach(e=>e.hostDisconnected?.())}attributeChangedCallback(e,t,s){this._$AK(e,s)}_$ET(e,t){let s=this.constructor.elementProperties.get(e),i=this.constructor._$Eu(e,s);if(i!==void 0&&s.reflect===!0){let r=(s.converter?.toAttribute!==void 0?s.converter:K).toAttribute(t,s.type);this._$Em=e,r==null?this.removeAttribute(i):this.setAttribute(i,r),this._$Em=null}}_$AK(e,t){let s=this.constructor,i=s._$Eh.get(e);if(i!==void 0&&this._$Em!==i){let r=s.getPropertyOptions(i),o=typeof r.converter=="function"?{fromAttribute:r.converter}:r.converter?.fromAttribute!==void 0?r.converter:K;this._$Em=i;let c=o.fromAttribute(t,r.type);this[i]=c??this._$Ej?.get(i)??c,this._$Em=null}}requestUpdate(e,t,s,i=!1,r){if(e!==void 0){let o=this.constructor;if(i===!1&&(r=this[e]),s??=o.getPropertyOptions(e),!((s.hasChanged??he)(r,t)||s.useDefault&&s.reflect&&r===this._$Ej?.get(e)&&!this.hasAttribute(o._$Eu(e,s))))return;this.C(e,t,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(e,t,{useDefault:s,reflect:i,wrapped:r},o){s&&!(this._$Ej??=new Map).has(e)&&(this._$Ej.set(e,o??t??this[e]),r!==!0||o!==void 0)||(this._$AL.has(e)||(this.hasUpdated||s||(t=void 0),this._$AL.set(e,t)),i===!0&&this._$Em!==e&&(this._$Eq??=new Set).add(e))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(t){Promise.reject(t)}let e=this.scheduleUpdate();return e!=null&&await e,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,r]of this._$Ep)this[i]=r;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[i,r]of s){let{wrapped:o}=r,c=this[i];o!==!0||this._$AL.has(i)||c===void 0||this.C(i,void 0,r,c)}}let e=!1,t=this._$AL;try{e=this.shouldUpdate(t),e?(this.willUpdate(t),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(t)):this._$EM()}catch(s){throw e=!1,this._$EM(),s}e&&this._$AE(t)}willUpdate(e){}_$AE(e){this._$EO?.forEach(t=>t.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(e)),this.updated(e)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(e){return!0}update(e){this._$Eq&&=this._$Eq.forEach(t=>this._$ET(t,this[t])),this._$EM()}updated(e){}firstUpdated(e){}};g.elementStyles=[],g.shadowRootOptions={mode:"open"},g[E("elementProperties")]=new Map,g[E("finalized")]=new Map,Le?.({ReactiveElement:g}),(M.reactiveElementVersions??=[]).push("2.1.2");var Q=globalThis,pe=n=>n,U=Q.trustedTypes,ue=U?U.createPolicy("lit-html",{createHTML:n=>n}):void 0,ve="$lit$",$=`lit$${Math.random().toFixed(9).slice(2)}$`,ye="?"+$,je=`<${ye}>`,b=document,T=()=>b.createComment(""),k=n=>n===null||typeof n!="object"&&typeof n!="function",G=Array.isArray,ze=n=>G(n)||typeof n?.[Symbol.iterator]=="function",F=`[ 	
\f\r]`,C=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,_e=/-->/g,me=/>/g,v=RegExp(`>|${F}(?:([^\\s"'>=/]+)(${F}*=${F}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),ge=/'/g,fe=/"/g,be=/^(?:script|style|textarea|title)$/i,X=n=>(e,...t)=>({_$litType$:n,strings:e,values:t}),a=X(1),it=X(2),rt=X(3),x=Symbol.for("lit-noChange"),l=Symbol.for("lit-nothing"),$e=new WeakMap,y=b.createTreeWalker(b,129);function xe(n,e){if(!G(n)||!n.hasOwnProperty("raw"))throw Error("invalid template strings array");return ue!==void 0?ue.createHTML(e):e}var qe=(n,e)=>{let t=n.length-1,s=[],i,r=e===2?"<svg>":e===3?"<math>":"",o=C;for(let c=0;c<t;c++){let d=n[c],p,u,h=-1,m=0;for(;m<d.length&&(o.lastIndex=m,u=o.exec(d),u!==null);)m=o.lastIndex,o===C?u[1]==="!--"?o=_e:u[1]!==void 0?o=me:u[2]!==void 0?(be.test(u[2])&&(i=RegExp("</"+u[2],"g")),o=v):u[3]!==void 0&&(o=v):o===v?u[0]===">"?(o=i??C,h=-1):u[1]===void 0?h=-2:(h=o.lastIndex-u[2].length,p=u[1],o=u[3]===void 0?v:u[3]==='"'?fe:ge):o===fe||o===ge?o=v:o===_e||o===me?o=C:(o=v,i=void 0);let f=o===v&&n[c+1].startsWith("/>")?" ":"";r+=o===C?d+je:h>=0?(s.push(p),d.slice(0,h)+ve+d.slice(h)+$+f):d+$+(h===-2?c:f)}return[xe(n,r+(n[t]||"<?>")+(e===2?"</svg>":e===3?"</math>":"")),s]},R=class n{constructor({strings:e,_$litType$:t},s){let i;this.parts=[];let r=0,o=0,c=e.length-1,d=this.parts,[p,u]=qe(e,t);if(this.el=n.createElement(p,s),y.currentNode=this.el.content,t===2||t===3){let h=this.el.content.firstChild;h.replaceWith(...h.childNodes)}for(;(i=y.nextNode())!==null&&d.length<c;){if(i.nodeType===1){if(i.hasAttributes())for(let h of i.getAttributeNames())if(h.endsWith(ve)){let m=u[o++],f=i.getAttribute(h).split($),D=/([.?@])?(.*)/.exec(m);d.push({type:1,index:r,name:D[2],strings:f,ctor:D[1]==="."?V:D[1]==="?"?W:D[1]==="@"?Y:A}),i.removeAttribute(h)}else h.startsWith($)&&(d.push({type:6,index:r}),i.removeAttribute(h));if(be.test(i.tagName)){let h=i.textContent.split($),m=h.length-1;if(m>0){i.textContent=U?U.emptyScript:"";for(let f=0;f<m;f++)i.append(h[f],T()),y.nextNode(),d.push({type:2,index:++r});i.append(h[m],T())}}}else if(i.nodeType===8)if(i.data===ye)d.push({type:2,index:r});else{let h=-1;for(;(h=i.data.indexOf($,h+1))!==-1;)d.push({type:7,index:r}),h+=$.length-1}r++}}static createElement(e,t){let s=b.createElement("template");return s.innerHTML=e,s}};function w(n,e,t=n,s){if(e===x)return e;let i=s!==void 0?t._$Co?.[s]:t._$Cl,r=k(e)?void 0:e._$litDirective$;return i?.constructor!==r&&(i?._$AO?.(!1),r===void 0?i=void 0:(i=new r(n),i._$AT(n,t,s)),s!==void 0?(t._$Co??=[])[s]=i:t._$Cl=i),i!==void 0&&(e=w(n,i._$AS(n,e.values),i,s)),e}var B=class{constructor(e,t){this._$AV=[],this._$AN=void 0,this._$AD=e,this._$AM=t}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(e){let{el:{content:t},parts:s}=this._$AD,i=(e?.creationScope??b).importNode(t,!0);y.currentNode=i;let r=y.nextNode(),o=0,c=0,d=s[0];for(;d!==void 0;){if(o===d.index){let p;d.type===2?p=new P(r,r.nextSibling,this,e):d.type===1?p=new d.ctor(r,d.name,d.strings,this,e):d.type===6&&(p=new J(r,this,e)),this._$AV.push(p),d=s[++c]}o!==d?.index&&(r=y.nextNode(),o++)}return y.currentNode=b,i}p(e){let t=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(e,s,t),t+=s.strings.length-2):s._$AI(e[t])),t++}},P=class n{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(e,t,s,i){this.type=2,this._$AH=l,this._$AN=void 0,this._$AA=e,this._$AB=t,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let e=this._$AA.parentNode,t=this._$AM;return t!==void 0&&e?.nodeType===11&&(e=t.parentNode),e}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(e,t=this){e=w(this,e,t),k(e)?e===l||e==null||e===""?(this._$AH!==l&&this._$AR(),this._$AH=l):e!==this._$AH&&e!==x&&this._(e):e._$litType$!==void 0?this.$(e):e.nodeType!==void 0?this.T(e):ze(e)?this.k(e):this._(e)}O(e){return this._$AA.parentNode.insertBefore(e,this._$AB)}T(e){this._$AH!==e&&(this._$AR(),this._$AH=this.O(e))}_(e){this._$AH!==l&&k(this._$AH)?this._$AA.nextSibling.data=e:this.T(b.createTextNode(e)),this._$AH=e}$(e){let{values:t,_$litType$:s}=e,i=typeof s=="number"?this._$AC(e):(s.el===void 0&&(s.el=R.createElement(xe(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(t);else{let r=new B(i,this),o=r.u(this.options);r.p(t),this.T(o),this._$AH=r}}_$AC(e){let t=$e.get(e.strings);return t===void 0&&$e.set(e.strings,t=new R(e)),t}k(e){G(this._$AH)||(this._$AH=[],this._$AR());let t=this._$AH,s,i=0;for(let r of e)i===t.length?t.push(s=new n(this.O(T()),this.O(T()),this,this.options)):s=t[i],s._$AI(r),i++;i<t.length&&(this._$AR(s&&s._$AB.nextSibling,i),t.length=i)}_$AR(e=this._$AA.nextSibling,t){for(this._$AP?.(!1,!0,t);e!==this._$AB;){let s=pe(e).nextSibling;pe(e).remove(),e=s}}setConnected(e){this._$AM===void 0&&(this._$Cv=e,this._$AP?.(e))}},A=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(e,t,s,i,r){this.type=1,this._$AH=l,this._$AN=void 0,this.element=e,this.name=t,this._$AM=i,this.options=r,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=l}_$AI(e,t=this,s,i){let r=this.strings,o=!1;if(r===void 0)e=w(this,e,t,0),o=!k(e)||e!==this._$AH&&e!==x,o&&(this._$AH=e);else{let c=e,d,p;for(e=r[0],d=0;d<r.length-1;d++)p=w(this,c[s+d],t,d),p===x&&(p=this._$AH[d]),o||=!k(p)||p!==this._$AH[d],p===l?e=l:e!==l&&(e+=(p??"")+r[d+1]),this._$AH[d]=p}o&&!i&&this.j(e)}j(e){e===l?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,e??"")}},V=class extends A{constructor(){super(...arguments),this.type=3}j(e){this.element[this.name]=e===l?void 0:e}},W=class extends A{constructor(){super(...arguments),this.type=4}j(e){this.element.toggleAttribute(this.name,!!e&&e!==l)}},Y=class extends A{constructor(e,t,s,i,r){super(e,t,s,i,r),this.type=5}_$AI(e,t=this){if((e=w(this,e,t,0)??l)===x)return;let s=this._$AH,i=e===l&&s!==l||e.capture!==s.capture||e.once!==s.once||e.passive!==s.passive,r=e!==l&&(s===l||i);i&&this.element.removeEventListener(this.name,this,s),r&&this.element.addEventListener(this.name,this,e),this._$AH=e}handleEvent(e){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,e):this._$AH.handleEvent(e)}},J=class{constructor(e,t,s){this.element=e,this.type=6,this._$AN=void 0,this._$AM=t,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(e){w(this,e)}};var Ke=Q.litHtmlPolyfillSupport;Ke?.(R,P),(Q.litHtmlVersions??=[]).push("3.3.3");var we=(n,e,t)=>{let s=t?.renderBefore??e,i=s._$litPart$;if(i===void 0){let r=t?.renderBefore??null;s._$litPart$=i=new P(e.insertBefore(T(),r),r,void 0,t??{})}return i._$AI(n),i};var Z=globalThis,_=class extends g{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let e=super.createRenderRoot();return this.renderOptions.renderBefore??=e.firstChild,e}update(e){let t=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(e),this._$Do=we(t,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return x}};_._$litElement$=!0,_.finalized=!0,Z.litElementHydrateSupport?.({LitElement:_});var Fe=Z.litElementPolyfillSupport;Fe?.({LitElement:_});(Z.litElementVersions??=[]).push("4.2.2");function Ae(n){return new Date(n.getFullYear(),n.getMonth(),n.getDate()).getTime()}function ee(n){let e=/^(\d{4})-(\d{2})-(\d{2})$/.exec(n);return e?new Date(Number(e[1]),Number(e[2])-1,Number(e[3])):null}function Se(n,e,t=new Date){if(!e)return"";let s=ee(e)??new Date(e);if(Number.isNaN(s.getTime()))return e;let i=Math.round((Ae(s)-Ae(t))/864e5);return Math.abs(i)<=14?new Intl.RelativeTimeFormat(n,{numeric:"auto"}).format(i,"day"):new Intl.DateTimeFormat(n,{day:"numeric",month:"short",year:s.getFullYear()===t.getFullYear()?void 0:"numeric"}).format(s)}function Ee(n,e,t=new Date){if(!e)return"";let s=new Date(e);if(Number.isNaN(s.getTime()))return e;let i=Math.round((s.getTime()-t.getTime())/6e4),r=new Intl.RelativeTimeFormat(n,{numeric:"auto"});if(Math.abs(i)<60)return r.format(i,"minute");let o=Math.round(i/60);return Math.abs(o)<48?r.format(o,"hour"):r.format(Math.round(o/24),"day")}function te(n,e){if(!e)return"";let t=ee(e)??new Date(e);return Number.isNaN(t.getTime())?e:new Intl.DateTimeFormat(n,{dateStyle:"full",timeStyle:ee(e)?void 0:"short"}).format(t)}function Ce(n,e){if(!e)return"";let t=/^(?:(\d+)\.)?(\d+):(\d+):(\d+)/.exec(e);if(!t)return e;let s=Number(t[1]??0),i=Number(t[2]),r=Number(t[3]),o=(c,d)=>new Intl.NumberFormat(n,{style:"unit",unit:d,unitDisplay:"narrow"}).format(c);return s?`${o(s,"day")} ${o(i,"hour")}`:i?`${o(i,"hour")} ${o(r,"minute")}`:o(Math.max(r,1),"minute")}function se(n,e){if(e==null)return"";let t=["byte","kilobyte","megabyte","gigabyte","terabyte","petabyte"],s=e,i=0;for(;s>=1e3&&i<t.length-1;)s/=1e3,i+=1;return new Intl.NumberFormat(n,{style:"unit",unit:t[i],unitDisplay:"short",maximumFractionDigits:s<10?1:0}).format(s)}function Te(n){try{return new URL(n).host}catch{return n}}var ke={no_entry:"Choose a HAarr application in the card options.",not_loaded:"{name} is not available. Check the integration.",error:"Could not read {name}: {error}",loading:"Loading\u2026",unavailable:"The application does not answer: the lists may be out of date.",active:"Active",failing:"Failing",health:"Health",health_ok:"OK",health_problems:"{count} problem(s)",failing_title:"Failing indexers",failing_none:"No failing indexer.",disabled_till:"disabled {when}",unadded_title:"Public indexers not added",unadded_none:"No public indexer waiting.",col_indexer:"Indexer",col_language:"Language",col_protocol:"Protocol",col_site:"Site",add:"Add",add_confirm:"Add {name} to Prowlarr?",add_yes:"Add",add_no:"Cancel",add_done:"{name} added to Prowlarr.",add_failed:"{name} was not added: {error}",test_all:"Test all",refresh:"Refresh",rss_sync:"RSS sync",search:"Search",upcoming_title:"Upcoming",upcoming_none:"No episode announced.",announced:"{count} announced",queue_title:"Downloading",queue_none:"Nothing downloading.",left:"{time} left",wanted_title:"Missing",wanted_none:"No missing episode.",missing:"{count} missing",health_title:"Health",health_none:"No problem reported.",disk_title:"Free space",disk_free:"{free} free",series_count:"{count} series",show_more:"Show {count} more",show_less:"Show less",more_info:"More info",today:"today",ed_entries:"Applications (one tab each)",ed_title:"Title (optional)",ed_sections:"Sections, in order",ed_max_items:"Rows per list",ed_show_posters:"Show posters",sec_indexers:"Prowlarr: indexers",sec_unadded:"Prowlarr: public indexers not added",sec_upcoming:"Sonarr: upcoming",sec_queue:"Sonarr: downloading",sec_wanted:"Sonarr: missing",sec_health:"Health and free space"},Be={no_entry:"Choisissez une application HAarr dans les options de la carte.",not_loaded:"{name} n'est pas disponible. V\xE9rifiez l'int\xE9gration.",error:"Lecture de {name} impossible : {error}",loading:"Chargement\u2026",unavailable:"L'application ne r\xE9pond pas : les listes ne sont peut-\xEAtre pas \xE0 jour.",active:"Actifs",failing:"En \xE9chec",health:"Sant\xE9",health_ok:"OK",health_problems:"{count} probl\xE8me(s)",failing_title:"Indexeurs en \xE9chec",failing_none:"Aucun indexeur en \xE9chec.",disabled_till:"d\xE9sactiv\xE9 {when}",unadded_title:"Indexeurs publics non ajout\xE9s",unadded_none:"Aucun indexeur public en attente.",col_indexer:"Indexeur",col_language:"Langue",col_protocol:"Protocole",col_site:"Site",add:"Ajouter",add_confirm:"Ajouter {name} \xE0 Prowlarr ?",add_yes:"Ajouter",add_no:"Annuler",add_done:"{name} ajout\xE9 \xE0 Prowlarr.",add_failed:"{name} n'a pas \xE9t\xE9 ajout\xE9 : {error}",test_all:"Tester tous",refresh:"Relire",rss_sync:"Synchro RSS",search:"Rechercher",upcoming_title:"\xC0 venir",upcoming_none:"Aucun \xE9pisode annonc\xE9.",announced:"{count} annonc\xE9(s)",queue_title:"En t\xE9l\xE9chargement",queue_none:"Aucun t\xE9l\xE9chargement en cours.",left:"reste {time}",wanted_title:"Manquants",wanted_none:"Aucun \xE9pisode manquant.",missing:"{count} manquant(s)",health_title:"Sant\xE9",health_none:"Aucun probl\xE8me signal\xE9.",disk_title:"Espace libre",disk_free:"{free} libres",series_count:"{count} s\xE9ries",show_more:"Afficher {count} de plus",show_less:"Afficher moins",more_info:"En savoir plus",today:"aujourd'hui",ed_entries:"Applications (un onglet chacune)",ed_title:"Titre (facultatif)",ed_sections:"Sections, dans l'ordre",ed_max_items:"Lignes par liste",ed_show_posters:"Afficher les affiches",sec_indexers:"Prowlarr : indexeurs",sec_unadded:"Prowlarr : indexeurs publics non ajout\xE9s",sec_upcoming:"Sonarr : \xE0 venir",sec_queue:"Sonarr : en t\xE9l\xE9chargement",sec_wanted:"Sonarr : manquants",sec_health:"Sant\xE9 et espace libre"},Ve={en:ke,fr:Be};function O(n){return n?.locale?.language??n?.language??"en"}function N(n,e,t={}){return(Ve[n.split("-")[0]]??ke)[e].replace(/\{(\w+)\}/g,(i,r)=>r in t?String(t[r]):`{${r}}`)}var Re=["indexers","unadded","upcoming","queue","wanted","health"];function We(n,e){return[{name:"entries",selector:{select:{multiple:!0,reorder:!0,mode:"list",options:e.map(t=>({value:t.entry_id,label:`${t.title} (${t.app_type})`}))}}},{name:"title",selector:{text:{}}},{name:"sections",selector:{select:{multiple:!0,reorder:!0,mode:"list",options:Re.map(t=>({value:t,label:N(n,`sec_${t}`)}))}}},{name:"max_items",selector:{number:{min:1,max:100,mode:"box"}}},{name:"show_posters",selector:{boolean:{}}}]}var Ye={entries:"ed_entries",title:"ed_title",sections:"ed_sections",max_items:"ed_max_items",show_posters:"ed_show_posters"},ie=class extends _{constructor(){super(...arguments);this._entries=[];this._loaded=!1}static{this.properties={hass:{attribute:!1},_config:{state:!0},_entries:{state:!0}}}setConfig(t){let{entry:s,...i}=t;this._config={...i,entries:i.entries?.length?i.entries:s?[s]:[]}}willUpdate(){this.hass&&!this._loaded&&(this._loaded=!0,this.hass.callWS({type:"haarr/entries"}).then(t=>{this._entries=t}).catch(()=>{this._entries=[]}))}render(){if(!this.hass||!this._config)return l;let t=O(this.hass),s={show_posters:!0,sections:Re,max_items:10,...this._config};return a`<ha-form
      .hass=${this.hass}
      .data=${s}
      .schema=${We(t,this._entries)}
      .computeLabel=${i=>N(t,Ye[i.name])}
      @value-changed=${this._changed}
    ></ha-form>`}_changed(t){t.stopPropagation();let s={...t.detail.value};s.title||delete s.title,this._config=s,this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:s},bubbles:!0,composed:!0}))}};customElements.get("haarr-card-editor")||customElements.define("haarr-card-editor",ie);var Je="0.4.0",Qe=5*6e4,Pe=10,Ge={prowlarr:["indexers","unadded","health"],sonarr:["upcoming","queue","wanted","health"]},re=["indexers","unadded","upcoming","queue","wanted","health"],Xe={prowlarr:"mdi:magnify-scan",sonarr:"mdi:television-classic"};function L(n){return n.entries?.length?n.entries:n.entry?[n.entry]:[]}var ne=class extends _{constructor(){super(...arguments);this._tabs={};this._selected=0;this._expanded=new Set;this._busy=new Set;this._notices={};this._signature="";this._fetching=new Set}static{this.properties={hass:{attribute:!1},_config:{state:!0},_tabs:{state:!0},_selected:{state:!0},_expanded:{state:!0},_busy:{state:!0},_confirm:{state:!0},_notices:{state:!0}}}static getConfigElement(){return document.createElement("haarr-card-editor")}static async getStubConfig(t){try{return{entries:(await t.callWS({type:"haarr/entries"})).map(i=>i.entry_id)}}catch{return{entries:[]}}}setConfig(t){if(!t)throw new Error("Invalid configuration");if(t.sections?.some(s=>!re.includes(s)))throw new Error(`sections: use ${re.join(", ")}`);this._config={...t},this._tabs={},this._signature="",this._selected>=L(this._config).length&&(this._selected=0),this.hass&&this._refreshIfNeeded(!0)}getCardSize(){return 8}getGridOptions(){return{columns:12,min_columns:6}}connectedCallback(){super.connectedCallback(),this._timer=window.setInterval(()=>this._refreshIfNeeded(!0),Qe)}disconnectedCallback(){super.disconnectedCallback(),window.clearInterval(this._timer)}willUpdate(t){t.has("hass")&&this._refreshIfNeeded(!1)}get _lang(){return O(this.hass)}_t(t,s){return N(this._lang,t,s)}_computeSignature(){if(!this.hass||!this._config)return"";let t=[];for(let s of L(this._config)){let i=this._tabs[s]?.data?.entities??{};for(let r of Object.values(i)){let o=this.hass.states[r];o&&t.push(`${r}:${o.last_updated}`)}}return t.join("|")}_refreshIfNeeded(t){if(!this.hass||!this._config)return;let s=L(this._config),i=this._computeSignature(),r=s.some(o=>!this._tabs[o]);if(!(!t&&!r&&i===this._signature)){this._signature=i;for(let o of s)this._fetch(o)}}async _fetch(t){if(!(!this.hass||this._fetching.has(t))){this._fetching.add(t);try{let s=await this.hass.callWS({type:"haarr/card_data",entry_id:t});this._tabs={...this._tabs,[t]:{data:s}},this._signature=this._computeSignature()}catch(s){let i=s?.message??String(s);this._tabs={...this._tabs,[t]:{...this._tabs[t],error:i}}}finally{this._fetching.delete(t)}}}async _press(t,s){let i=t.entities[`button.${s}`];if(!this.hass||!i)return;let r=`${t.entry_id}:${s}`;this._busy=new Set([...this._busy,r]);try{await this.hass.callService("button","press",{entity_id:i}),await this._fetch(t.entry_id)}finally{let o=new Set(this._busy);o.delete(r),this._busy=o}}async _addIndexer(t,s){if(!this.hass)return;let i=s.definition_name||s.name,r=`${t.entry_id}:add:${i}`;this._confirm=void 0,this._busy=new Set([...this._busy,r]);try{await this.hass.callService("haarr","add_indexer",{config_entry_id:t.entry_id,name:i}),this._notices={...this._notices,[t.entry_id]:{ok:!0,text:this._t("add_done",{name:s.name})}},await this._fetch(t.entry_id)}catch(o){let c=o?.message??String(o);this._notices={...this._notices,[t.entry_id]:{ok:!1,text:this._t("add_failed",{name:s.name,error:c})}}}finally{let o=new Set(this._busy);o.delete(r),this._busy=o}}_addCell(t,s){if(!this.hass?.user?.is_admin)return l;let i=s.definition_name||s.name,r=`${t.entry_id}:${i}`;return this._busy.has(`${t.entry_id}:add:${i}`)?a`<td class="add"><ha-icon icon="mdi:loading"></ha-icon></td>`:this._confirm===r?a`<td class="add confirm">
        <span>${this._t("add_confirm",{name:s.name})}</span>
        <button class="link" @click=${()=>this._addIndexer(t,s)}>
          ${this._t("add_yes")}
        </button>
        <button class="link muted" @click=${()=>this._confirm=void 0}>
          ${this._t("add_no")}
        </button>
      </td>`:a`<td class="add">
      <button class="link" @click=${()=>this._confirm=r}>${this._t("add")}</button>
    </td>`}_moreInfo(t){t&&this.dispatchEvent(new CustomEvent("hass-more-info",{detail:{entityId:t},bubbles:!0,composed:!0}))}_sections(t){let s=Ge[t]??["health"];return(this._config?.sections?.length?this._config.sections:re).filter(r=>s.includes(r))}get _maxItems(){let t=Number(this._config?.max_items??Pe);return Number.isFinite(t)&&t>0?Math.floor(t):Pe}_shown(t,s){return this._expanded.has(t)?s:s.slice(0,this._maxItems)}_toggle(t,s){let i=s-this._maxItems;if(i<=0)return l;let r=this._expanded.has(t);return a`<button class="link more" @click=${()=>{let c=new Set(this._expanded);r?c.delete(t):c.add(t),this._expanded=c}}>
      ${r?this._t("show_less"):this._t("show_more",{count:i})}
    </button>`}_limited(t,s,i){return a`${this._shown(t,s).map(i)}${this._toggle(t,s.length)}`}_action(t,s,i,r){if(!t.entities[`button.${s}`])return l;let o=this._busy.has(`${t.entry_id}:${s}`);return a`<button
      class="action"
      ?disabled=${o}
      @click=${()=>this._press(t,s)}
    >
      <ha-icon .icon=${o?"mdi:loading":r}></ha-icon>${this._t(i)}
    </button>`}_empty(t){return a`<div class="empty">${this._t(t)}</div>`}_prowlarrIndexers(t,s){let i=s.failing??[],r=t.health.length,o=(c,d,p,u)=>a`<button
      class="pill ${p}"
      @click=${()=>this._moreInfo(t.entities[u])}
    >
      <span class="value">${d}</span><span class="label">${this._t(c)}</span>
    </button>`;return a`<section>
      <div class="pills">
        ${o("active",s.active===null?"\u2013":`${s.active}/${s.total}`,"ok","sensor.active_indexers")}
        ${o("failing",s.failing===null?"\u2013":String(i.length),i.length?"warn":"ok","sensor.failing_indexers")}
        ${o("health",r?this._t("health_problems",{count:r}):this._t("health_ok"),r?"error":"ok","binary_sensor.health")}
      </div>
      ${i.length?a`<h3>${this._t("failing_title")}</h3>
            ${this._limited(`${t.entry_id}:failing`,i,c=>a`<div class="row">
                <ha-icon class="warn" icon="mdi:alert-circle-outline"></ha-icon>
                <div class="main"><div class="name">${c.name}</div></div>
                <div class="side" title=${te(this._lang,c.disabled_till)}>
                  ${this._t("disabled_till",{when:Ee(this._lang,c.disabled_till)})}
                </div>
              </div>`)}`:l}
    </section>`}_prowlarrUnadded(t,s){let i=s.unadded??[],r=this._notices[t.entry_id];return a`<section>
      <h3>
        ${this._t("unadded_title")}
        ${s.unadded?a`<span class="count">${i.length}</span>`:l}
      </h3>
      ${r?a`<div class="notice ${r.ok?"ok":"warn"}">${r.text}</div>`:l}
      ${i.length?a`<table>
            <thead>
              <tr>
                <th>${this._t("col_indexer")}</th>
                <th>${this._t("col_language")}</th>
                <th class="narrow">${this._t("col_protocol")}</th>
                <th>${this._t("col_site")}</th>
                ${this.hass?.user?.is_admin?a`<th></th>`:l}
              </tr>
            </thead>
            <tbody>
              ${this._shown(`${t.entry_id}:unadded`,i).map(o=>a`<tr>
                  <td>${o.name}</td>
                  <td>${o.language}</td>
                  <td class="narrow">${o.protocol}</td>
                  <td>
                    <a href=${o.url} target="_blank" rel="noreferrer">${Te(o.url)}</a>
                  </td>
                  ${this._addCell(t,o)}
                </tr>`)}
            </tbody>
          </table>
          ${this._toggle(`${t.entry_id}:unadded`,i.length)}`:this._empty("unadded_none")}
    </section>`}_sonarrUpcoming(t,s){let i=s.upcoming??[],r=this._config?.show_posters!==!1;return a`<section>
      <h3>
        ${this._t("upcoming_title")}
        ${s.upcoming?a`<span class="count">${i.length}</span>`:l}
      </h3>
      ${i.length?this._limited(`${t.entry_id}:upcoming`,i,o=>a`<div class="row">
              ${r?o.poster?a`<img
                      class="poster"
                      src=${o.poster}
                      alt=""
                      loading="lazy"
                      @error=${c=>{c.target.style.visibility="hidden"}}
                    />`:a`<div class="poster none"><ha-icon icon="mdi:television"></ha-icon></div>`:l}
              <div class="main">
                <div class="name">${o.series}</div>
                <div class="sub">
                  ${o.next_episode}${o.title?a` · ${o.title}`:l}
                </div>
              </div>
              <div class="side">
                <div title=${te(this._lang,o.air_date??o.date)}>
                  ${Se(this._lang,o.date)}
                </div>
                <div class="sub">${this._t("announced",{count:o.episodes})}</div>
              </div>
            </div>`):this._empty("upcoming_none")}
    </section>`}_sonarrQueue(t,s){let i=s.queue??[];return a`<section>
      <h3>
        ${this._t("queue_title")}
        ${s.queue_total!==null?a`<span class="count">${s.queue_total}</span>`:l}
      </h3>
      ${i.length?this._limited(`${t.entry_id}:queue`,i,r=>a`<div class="row queue">
              <div class="main">
                <div class="name">
                  ${r.series??r.title}${r.episode?a` ${r.episode}`:l}
                </div>
                <div class="bar" role="progressbar" aria-valuenow=${r.progress}
                  aria-valuemin="0" aria-valuemax="100">
                  <div style="width: ${Math.min(Math.max(r.progress,0),100)}%"></div>
                </div>
                <div class="sub">
                  ${Math.round(r.progress)} %
                  ${r.time_left?a` · ${this._t("left",{time:Ce(this._lang,r.time_left)})}`:l}
                  ${r.status?a` · ${r.status}`:l}
                </div>
              </div>
            </div>`):this._empty("queue_none")}
    </section>`}_sonarrWanted(t,s){let i=s.wanted??[];return a`<section>
      <h3>
        ${this._t("wanted_title")}
        ${s.wanted_total!==null?a`<span class="count">${s.wanted_total}</span>`:l}
        <span class="spacer"></span>
        ${i.length?this._action(t,"search_missing","search","mdi:magnify"):l}
      </h3>
      ${i.length?this._limited(`${t.entry_id}:wanted`,i,r=>a`<div class="row">
              <div class="main">
                <div class="name">${r.series}</div>
                <div class="chips">
                  ${r.episodes.slice(0,3).map(o=>a`<span class="chip">${o}</span>`)}
                  ${r.episodes.length>3?a`<span class="sub">…</span>`:l}
                </div>
              </div>
              <div class="side">${this._t("missing",{count:r.missing})}</div>
            </div>`):this._empty("wanted_none")}
    </section>`}_health(t){let s=t.sonarr?.disk_space??[];return a`<section class="footer">
      ${t.health.length?t.health.map(i=>a`<div class="row">
              <ha-icon
                class=${i.type==="error"?"error":"warn"}
                icon="mdi:alert-outline"
              ></ha-icon>
              <div class="main">
                <div>${i.message}</div>
                ${i.source?a`<div class="sub">${i.source}</div>`:l}
              </div>
              ${i.wiki_url?a`<a class="side" href=${i.wiki_url} target="_blank" rel="noreferrer"
                    >${this._t("more_info")}</a
                  >`:l}
            </div>`):a`<div class="healthy">
            <ha-icon icon="mdi:check-circle-outline"></ha-icon>${this._t("health_none")}
            ${t.sonarr?.series_count!=null?a`<span class="sub"
                  >· ${this._t("series_count",{count:t.sonarr.series_count})}</span
                >`:l}
          </div>`}
      ${s.map(i=>a`<div class="disk">
          <div class="disk-head">
            <span>${i.path}</span>
            <span class="sub">
              ${i.free!==null?this._t("disk_free",{free:se(this._lang,i.free)}):""}
              ${i.total?a` / ${se(this._lang,i.total)}`:l}
            </span>
          </div>
          ${i.free_percent!==null?a`<div class="bar ${i.free_percent<10?"low":""}">
                <div style="width: ${100-i.free_percent}%"></div>
              </div>`:l}
        </div>`)}
    </section>`}_renderSection(t,s){let i=s.prowlarr,r=s.sonarr;switch(t){case"indexers":return i?this._prowlarrIndexers(s,i):l;case"unadded":return i?this._prowlarrUnadded(s,i):l;case"upcoming":return r?this._sonarrUpcoming(s,r):l;case"queue":return r?this._sonarrQueue(s,r):l;case"wanted":return r?this._sonarrWanted(s,r):l;case"health":return this._health(s)}}_renderTab(t){let s=this._tabs[t];if(!s?.data)return s?.error?a`<div class="message error">
          ${this._t("error",{name:t,error:s.error})}
        </div>`:a`<div class="message">${this._t("loading")}</div>`;let i=s.data;return a`
      ${!i.available||s.error?a`<div class="message warn">${s.error??this._t("unavailable")}</div>`:l}
      ${this._sections(i.app_type).map(r=>this._renderSection(r,i))}
      <div class="actions">
        ${i.app_type==="prowlarr"?this._action(i,"test_all_indexers","test_all","mdi:check-network-outline"):l}
        ${i.app_type==="sonarr"?this._action(i,"rss_sync","rss_sync","mdi:rss"):l}
        ${this._action(i,"refresh","refresh","mdi:refresh")}
      </div>
    `}render(){if(!this._config||!this.hass)return a``;let t=L(this._config);if(!t.length)return a`<ha-card><div class="message">${this._t("no_entry")}</div></ha-card>`;let s=t[Math.min(this._selected,t.length-1)];return a`<ha-card>
      ${this._config.title?a`<h1 class="title">${this._config.title}</h1>`:l}
      ${t.length>1?a`<div class="tabs" role="tablist">
            ${t.map((i,r)=>{let o=this._tabs[i]?.data,c=o?o.health.length:0;return a`<button
                role="tab"
                class="tab ${i===s?"selected":""}"
                aria-selected=${i===s}
                @click=${()=>{this._selected=r}}
              >
                <ha-icon .icon=${Xe[o?.app_type??""]??"mdi:application"}></ha-icon>
                <span>${o?.title??"\u2026"}</span>
                ${c?a`<span class="dot"></span>`:l}
              </button>`})}
          </div>`:l}
      <div class="content">${this._renderTab(s)}</div>
    </ha-card>`}static{this.styles=z`
    :host {
      --haarr-ok: var(--success-color, #43a047);
      --haarr-warn: var(--warning-color, #ffa600);
      --haarr-error: var(--error-color, #db4437);
    }
    ha-card {
      overflow: hidden;
    }
    .title {
      margin: 0;
      padding: 16px 16px 0;
      font-size: var(--ha-card-header-font-size, 1.4em);
      font-weight: var(--ha-font-weight-normal, 400);
      color: var(--ha-card-header-color, var(--primary-text-color));
    }
    .tabs {
      display: flex;
      gap: 4px;
      padding: 8px 8px 0;
      border-bottom: 1px solid var(--divider-color);
      overflow-x: auto;
    }
    .tab {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 8px 12px;
      border: none;
      border-bottom: 2px solid transparent;
      background: none;
      color: var(--secondary-text-color);
      font: inherit;
      cursor: pointer;
      white-space: nowrap;
    }
    .tab.selected {
      color: var(--primary-color);
      border-bottom-color: var(--primary-color);
    }
    .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--haarr-error);
    }
    .content {
      padding: 8px 16px 12px;
    }
    section + section {
      border-top: 1px solid var(--divider-color);
    }
    section {
      padding: 8px 0;
    }
    h3 {
      display: flex;
      align-items: center;
      gap: 8px;
      margin: 4px 0 8px;
      font-size: 1em;
      font-weight: var(--ha-font-weight-medium, 500);
    }
    .count {
      padding: 0 8px;
      border-radius: 10px;
      background: var(--secondary-background-color);
      color: var(--secondary-text-color);
      font-size: 0.85em;
    }
    .spacer {
      flex: 1;
    }
    .pills {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    .pill {
      display: flex;
      flex-direction: column;
      align-items: flex-start;
      min-width: 88px;
      padding: 6px 12px;
      border: 1px solid var(--divider-color);
      border-left: 4px solid var(--haarr-ok);
      border-radius: 8px;
      background: none;
      color: var(--primary-text-color);
      font: inherit;
      cursor: pointer;
      text-align: left;
    }
    .pills + h3 {
      margin-top: 12px;
    }
    .pill.warn {
      border-left-color: var(--haarr-warn);
    }
    .pill.error {
      border-left-color: var(--haarr-error);
    }
    .pill .value {
      font-size: 1.2em;
      font-weight: var(--ha-font-weight-medium, 500);
    }
    .pill .label,
    .sub {
      color: var(--secondary-text-color);
      font-size: 0.85em;
    }
    .row {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 6px 0;
    }
    .main {
      flex: 1;
      min-width: 0;
    }
    .name {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
    .side {
      text-align: right;
      white-space: nowrap;
    }
    .poster {
      width: 40px;
      height: 60px;
      flex: none;
      border-radius: 4px;
      object-fit: cover;
      background: var(--secondary-background-color);
    }
    .poster.none {
      display: flex;
      align-items: center;
      justify-content: center;
      color: var(--secondary-text-color);
    }
    .chips {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin-top: 2px;
    }
    .chip {
      padding: 0 6px;
      border-radius: 4px;
      background: var(--secondary-background-color);
      font-size: 0.8em;
    }
    .bar {
      height: 6px;
      margin: 4px 0 2px;
      border-radius: 3px;
      background: var(--secondary-background-color);
      overflow: hidden;
    }
    .bar > div {
      height: 100%;
      background: var(--primary-color);
    }
    .bar.low > div {
      background: var(--haarr-error);
    }
    table {
      width: 100%;
      border-collapse: collapse;
    }
    th,
    td {
      padding: 4px 6px 4px 0;
      text-align: left;
      vertical-align: top;
    }
    th {
      color: var(--secondary-text-color);
      font-weight: var(--ha-font-weight-normal, 400);
      font-size: 0.85em;
    }
    tbody tr + tr td {
      border-top: 1px solid var(--divider-color);
    }
    a {
      color: var(--primary-color);
      text-decoration: none;
    }
    .disk {
      padding: 4px 0;
    }
    .disk-head {
      display: flex;
      justify-content: space-between;
      gap: 8px;
    }
    .healthy {
      display: flex;
      align-items: center;
      gap: 8px;
      color: var(--secondary-text-color);
    }
    .healthy ha-icon,
    ha-icon.ok {
      color: var(--haarr-ok);
    }
    ha-icon.warn {
      color: var(--haarr-warn);
    }
    ha-icon.error {
      color: var(--haarr-error);
    }
    .empty,
    .message {
      padding: 8px 0;
      color: var(--secondary-text-color);
    }
    .message.warn {
      color: var(--haarr-warn);
    }
    .message.error {
      color: var(--haarr-error);
    }
    .actions {
      display: flex;
      flex-wrap: wrap;
      justify-content: flex-end;
      gap: 8px;
      padding-top: 8px;
      border-top: 1px solid var(--divider-color);
    }
    .action {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      padding: 6px 10px;
      border: none;
      border-radius: 18px;
      background: none;
      color: var(--primary-color);
      font: inherit;
      font-weight: var(--ha-font-weight-medium, 500);
      cursor: pointer;
    }
    .action:hover {
      background: var(--secondary-background-color);
    }
    .action[disabled] {
      opacity: 0.6;
      cursor: progress;
    }
    .action ha-icon {
      --mdc-icon-size: 18px;
    }
    .link {
      border: none;
      background: none;
      color: var(--primary-color);
      font: inherit;
      cursor: pointer;
      padding: 4px 0;
    }
    .link.muted {
      color: var(--secondary-text-color);
    }
    td.add {
      text-align: end;
      white-space: nowrap;
    }
    td.add.confirm {
      white-space: normal;
    }
    td.add .link {
      margin-inline-start: 8px;
    }
    .notice {
      margin: 4px 0 8px;
      font-size: 0.9em;
    }
    .notice.ok {
      color: var(--haarr-ok);
    }
    .notice.warn {
      color: var(--haarr-warn);
    }
    @media (max-width: 450px) {
      .content {
        padding: 8px 12px 12px;
      }
      .narrow {
        display: none;
      }
    }
  `}};customElements.get("haarr-card")||(customElements.define("haarr-card",ne),(window.customCards??=[]).push({type:"haarr-card",name:"HAarr",description:"Prowlarr and Sonarr: indexers, upcoming episodes, downloads, missing.",preview:!1,documentationURL:"https://github.com/lunarok/ha-haarr/blob/main/docs/en/card.md"}),console.info(`%c HAARR-CARD %c ${Je} `,"color: white; background: #3f51b5",""));export{re as ALL_SECTIONS,Ge as APP_SECTIONS,Je as CARD_VERSION,ne as HaarrCard,L as configEntries};
/*! Bundled license information:

@lit/reactive-element/css-tag.js:
  (**
   * @license
   * Copyright 2019 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   *)

@lit/reactive-element/reactive-element.js:
lit-html/lit-html.js:
lit-element/lit-element.js:
  (**
   * @license
   * Copyright 2017 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   *)

lit-html/is-server.js:
  (**
   * @license
   * Copyright 2022 Google LLC
   * SPDX-License-Identifier: BSD-3-Clause
   *)
*/

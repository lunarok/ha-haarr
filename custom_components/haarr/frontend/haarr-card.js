var I=globalThis,H=I.ShadowRoot&&(I.ShadyCSS===void 0||I.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,j=Symbol(),de=new WeakMap,S=class{constructor(t,e,s){if(this._$cssResult$=!0,s!==j)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(H&&t===void 0){let s=e!==void 0&&e.length===1;s&&(t=de.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&de.set(e,t))}return t}toString(){return this.cssText}},ce=a=>new S(typeof a=="string"?a:a+"",void 0,j),z=(a,...t)=>{let e=a.length===1?a[0]:t.reduce((s,i,n)=>s+(r=>{if(r._$cssResult$===!0)return r.cssText;if(typeof r=="number")return r;throw Error("Value passed to 'css' function must be a 'css' function result: "+r+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+a[n+1],a[0]);return new S(e,a,j)},he=(a,t)=>{if(H)a.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let s=document.createElement("style"),i=I.litNonce;i!==void 0&&s.setAttribute("nonce",i),s.textContent=e.cssText,a.appendChild(s)}},K=H?a=>a:a=>a instanceof CSSStyleSheet?(t=>{let e="";for(let s of t.cssRules)e+=s.cssText;return ce(e)})(a):a;var{is:Ie,defineProperty:He,getOwnPropertyDescriptor:Ue,getOwnPropertyNames:Me,getOwnPropertySymbols:Oe,getPrototypeOf:Le}=Object,U=globalThis,ue=U.trustedTypes,qe=ue?ue.emptyScript:"",je=U.reactiveElementPolyfillSupport,C=(a,t)=>a,F={toAttribute(a,t){switch(t){case Boolean:a=a?qe:null;break;case Object:case Array:a=a==null?a:JSON.stringify(a)}return a},fromAttribute(a,t){let e=a;switch(t){case Boolean:e=a!==null;break;case Number:e=a===null?null:Number(a);break;case Object:case Array:try{e=JSON.parse(a)}catch{e=null}}return e}},_e=(a,t)=>!Ie(a,t),pe={attribute:!0,type:String,converter:F,reflect:!1,useDefault:!1,hasChanged:_e};Symbol.metadata??=Symbol("metadata"),U.litPropertyMetadata??=new WeakMap;var g=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=pe){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(t,s,e);i!==void 0&&He(this.prototype,t,i)}}static getPropertyDescriptor(t,e,s){let{get:i,set:n}=Ue(this.prototype,t)??{get(){return this[e]},set(r){this[e]=r}};return{get:i,set(r){let c=i?.call(this);n?.call(this,r),this.requestUpdate(t,c,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??pe}static _$Ei(){if(this.hasOwnProperty(C("elementProperties")))return;let t=Le(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(C("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(C("properties"))){let e=this.properties,s=[...Me(e),...Oe(e)];for(let i of s)this.createProperty(i,e[i])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[s,i]of e)this.elementProperties.set(s,i)}this._$Eh=new Map;for(let[e,s]of this.elementProperties){let i=this._$Eu(e,s);i!==void 0&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let s=new Set(t.flat(1/0).reverse());for(let i of s)e.unshift(K(i))}else t!==void 0&&e.push(K(t));return e}static _$Eu(t,e){let s=e.attribute;return s===!1?void 0:typeof s=="string"?s:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let s of e.keys())this.hasOwnProperty(s)&&(t.set(s,this[s]),delete this[s]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return he(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){let s=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,s);if(i!==void 0&&s.reflect===!0){let n=(s.converter?.toAttribute!==void 0?s.converter:F).toAttribute(e,s.type);this._$Em=t,n==null?this.removeAttribute(i):this.setAttribute(i,n),this._$Em=null}}_$AK(t,e){let s=this.constructor,i=s._$Eh.get(t);if(i!==void 0&&this._$Em!==i){let n=s.getPropertyOptions(i),r=typeof n.converter=="function"?{fromAttribute:n.converter}:n.converter?.fromAttribute!==void 0?n.converter:F;this._$Em=i;let c=r.fromAttribute(e,n.type);this[i]=c??this._$Ej?.get(i)??c,this._$Em=null}}requestUpdate(t,e,s,i=!1,n){if(t!==void 0){let r=this.constructor;if(i===!1&&(n=this[t]),s??=r.getPropertyOptions(t),!((s.hasChanged??_e)(n,e)||s.useDefault&&s.reflect&&n===this._$Ej?.get(t)&&!this.hasAttribute(r._$Eu(t,s))))return;this.C(t,e,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:i,wrapped:n},r){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,r??e??this[t]),n!==!0||r!==void 0)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),i===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,n]of this._$Ep)this[i]=n;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[i,n]of s){let{wrapped:r}=n,c=this[i];r!==!0||this._$AL.has(i)||c===void 0||this.C(i,void 0,n,c)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(e)):this._$EM()}catch(s){throw t=!1,this._$EM(),s}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};g.elementStyles=[],g.shadowRootOptions={mode:"open"},g[C("elementProperties")]=new Map,g[C("finalized")]=new Map,je?.({ReactiveElement:g}),(U.reactiveElementVersions??=[]).push("2.1.2");var G=globalThis,me=a=>a,M=G.trustedTypes,ge=M?M.createPolicy("lit-html",{createHTML:a=>a}):void 0,we="$lit$",$=`lit$${Math.random().toFixed(9).slice(2)}$`,xe="?"+$,ze=`<${xe}>`,b=document,R=()=>b.createComment(""),T=a=>a===null||typeof a!="object"&&typeof a!="function",X=Array.isArray,Ke=a=>X(a)||typeof a?.[Symbol.iterator]=="function",B=`[ 	
\f\r]`,E=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,fe=/-->/g,$e=/>/g,v=RegExp(`>|${B}(?:([^\\s"'>=/]+)(${B}*=${B}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),ve=/'/g,ye=/"/g,Ae=/^(?:script|style|textarea|title)$/i,Z=a=>(t,...e)=>({_$litType$:a,strings:t,values:e}),o=Z(1),nt=Z(2),rt=Z(3),w=Symbol.for("lit-noChange"),l=Symbol.for("lit-nothing"),be=new WeakMap,y=b.createTreeWalker(b,129);function Se(a,t){if(!X(a)||!a.hasOwnProperty("raw"))throw Error("invalid template strings array");return ge!==void 0?ge.createHTML(t):t}var Fe=(a,t)=>{let e=a.length-1,s=[],i,n=t===2?"<svg>":t===3?"<math>":"",r=E;for(let c=0;c<e;c++){let d=a[c],u,p,h=-1,m=0;for(;m<d.length&&(r.lastIndex=m,p=r.exec(d),p!==null);)m=r.lastIndex,r===E?p[1]==="!--"?r=fe:p[1]!==void 0?r=$e:p[2]!==void 0?(Ae.test(p[2])&&(i=RegExp("</"+p[2],"g")),r=v):p[3]!==void 0&&(r=v):r===v?p[0]===">"?(r=i??E,h=-1):p[1]===void 0?h=-2:(h=r.lastIndex-p[2].length,u=p[1],r=p[3]===void 0?v:p[3]==='"'?ye:ve):r===ye||r===ve?r=v:r===fe||r===$e?r=E:(r=v,i=void 0);let f=r===v&&a[c+1].startsWith("/>")?" ":"";n+=r===E?d+ze:h>=0?(s.push(u),d.slice(0,h)+we+d.slice(h)+$+f):d+$+(h===-2?c:f)}return[Se(a,n+(a[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),s]},k=class a{constructor({strings:t,_$litType$:e},s){let i;this.parts=[];let n=0,r=0,c=t.length-1,d=this.parts,[u,p]=Fe(t,e);if(this.el=a.createElement(u,s),y.currentNode=this.el.content,e===2||e===3){let h=this.el.content.firstChild;h.replaceWith(...h.childNodes)}for(;(i=y.nextNode())!==null&&d.length<c;){if(i.nodeType===1){if(i.hasAttributes())for(let h of i.getAttributeNames())if(h.endsWith(we)){let m=p[r++],f=i.getAttribute(h).split($),D=/([.?@])?(.*)/.exec(m);d.push({type:1,index:n,name:D[2],strings:f,ctor:D[1]==="."?V:D[1]==="?"?Y:D[1]==="@"?Q:A}),i.removeAttribute(h)}else h.startsWith($)&&(d.push({type:6,index:n}),i.removeAttribute(h));if(Ae.test(i.tagName)){let h=i.textContent.split($),m=h.length-1;if(m>0){i.textContent=M?M.emptyScript:"";for(let f=0;f<m;f++)i.append(h[f],R()),y.nextNode(),d.push({type:2,index:++n});i.append(h[m],R())}}}else if(i.nodeType===8)if(i.data===xe)d.push({type:2,index:n});else{let h=-1;for(;(h=i.data.indexOf($,h+1))!==-1;)d.push({type:7,index:n}),h+=$.length-1}n++}}static createElement(t,e){let s=b.createElement("template");return s.innerHTML=t,s}};function x(a,t,e=a,s){if(t===w)return t;let i=s!==void 0?e._$Co?.[s]:e._$Cl,n=T(t)?void 0:t._$litDirective$;return i?.constructor!==n&&(i?._$AO?.(!1),n===void 0?i=void 0:(i=new n(a),i._$AT(a,e,s)),s!==void 0?(e._$Co??=[])[s]=i:e._$Cl=i),i!==void 0&&(t=x(a,i._$AS(a,t.values),i,s)),t}var W=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:s}=this._$AD,i=(t?.creationScope??b).importNode(e,!0);y.currentNode=i;let n=y.nextNode(),r=0,c=0,d=s[0];for(;d!==void 0;){if(r===d.index){let u;d.type===2?u=new P(n,n.nextSibling,this,t):d.type===1?u=new d.ctor(n,d.name,d.strings,this,t):d.type===6&&(u=new J(n,this,t)),this._$AV.push(u),d=s[++c]}r!==d?.index&&(n=y.nextNode(),r++)}return y.currentNode=b,i}p(t){let e=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}},P=class a{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,i){this.type=2,this._$AH=l,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=x(this,t,e),T(t)?t===l||t==null||t===""?(this._$AH!==l&&this._$AR(),this._$AH=l):t!==this._$AH&&t!==w&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):Ke(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==l&&T(this._$AH)?this._$AA.nextSibling.data=t:this.T(b.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:s}=t,i=typeof s=="number"?this._$AC(t):(s.el===void 0&&(s.el=k.createElement(Se(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(e);else{let n=new W(i,this),r=n.u(this.options);n.p(e),this.T(r),this._$AH=n}}_$AC(t){let e=be.get(t.strings);return e===void 0&&be.set(t.strings,e=new k(t)),e}k(t){X(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,s,i=0;for(let n of t)i===e.length?e.push(s=new a(this.O(R()),this.O(R()),this,this.options)):s=e[i],s._$AI(n),i++;i<e.length&&(this._$AR(s&&s._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let s=me(t).nextSibling;me(t).remove(),t=s}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},A=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,i,n){this.type=1,this._$AH=l,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=n,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=l}_$AI(t,e=this,s,i){let n=this.strings,r=!1;if(n===void 0)t=x(this,t,e,0),r=!T(t)||t!==this._$AH&&t!==w,r&&(this._$AH=t);else{let c=t,d,u;for(t=n[0],d=0;d<n.length-1;d++)u=x(this,c[s+d],e,d),u===w&&(u=this._$AH[d]),r||=!T(u)||u!==this._$AH[d],u===l?t=l:t!==l&&(t+=(u??"")+n[d+1]),this._$AH[d]=u}r&&!i&&this.j(t)}j(t){t===l?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},V=class extends A{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===l?void 0:t}},Y=class extends A{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==l)}},Q=class extends A{constructor(t,e,s,i,n){super(t,e,s,i,n),this.type=5}_$AI(t,e=this){if((t=x(this,t,e,0)??l)===w)return;let s=this._$AH,i=t===l&&s!==l||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,n=t!==l&&(s===l||i);i&&this.element.removeEventListener(this.name,this,s),n&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},J=class{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){x(this,t)}};var Be=G.litHtmlPolyfillSupport;Be?.(k,P),(G.litHtmlVersions??=[]).push("3.3.3");var Ce=(a,t,e)=>{let s=e?.renderBefore??t,i=s._$litPart$;if(i===void 0){let n=e?.renderBefore??null;s._$litPart$=i=new P(t.insertBefore(R(),n),n,void 0,e??{})}return i._$AI(a),i};var ee=globalThis,_=class extends g{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=Ce(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return w}};_._$litElement$=!0,_.finalized=!0,ee.litElementHydrateSupport?.({LitElement:_});var We=ee.litElementPolyfillSupport;We?.({LitElement:_});(ee.litElementVersions??=[]).push("4.2.2");function Ee(a){return new Date(a.getFullYear(),a.getMonth(),a.getDate()).getTime()}function te(a){let t=/^(\d{4})-(\d{2})-(\d{2})$/.exec(a);return t?new Date(Number(t[1]),Number(t[2])-1,Number(t[3])):null}function se(a,t,e=new Date){if(!t)return"";let s=te(t)??new Date(t);if(Number.isNaN(s.getTime()))return t;let i=Math.round((Ee(s)-Ee(e))/864e5);return Math.abs(i)<=14?new Intl.RelativeTimeFormat(a,{numeric:"auto"}).format(i,"day"):new Intl.DateTimeFormat(a,{day:"numeric",month:"short",year:s.getFullYear()===e.getFullYear()?void 0:"numeric"}).format(s)}function Re(a,t,e=new Date){if(!t)return"";let s=new Date(t);if(Number.isNaN(s.getTime()))return t;let i=Math.round((s.getTime()-e.getTime())/6e4),n=new Intl.RelativeTimeFormat(a,{numeric:"auto"});if(Math.abs(i)<60)return n.format(i,"minute");let r=Math.round(i/60);return Math.abs(r)<48?n.format(r,"hour"):n.format(Math.round(r/24),"day")}function O(a,t){if(!t)return"";let e=te(t)??new Date(t);return Number.isNaN(e.getTime())?t:new Intl.DateTimeFormat(a,{dateStyle:"full",timeStyle:te(t)?void 0:"short"}).format(e)}function Te(a,t){if(!t)return"";let e=/^(?:(\d+)\.)?(\d+):(\d+):(\d+)/.exec(t);if(!e)return t;let s=Number(e[1]??0),i=Number(e[2]),n=Number(e[3]),r=(c,d)=>new Intl.NumberFormat(a,{style:"unit",unit:d,unitDisplay:"narrow"}).format(c);return s?`${r(s,"day")} ${r(i,"hour")}`:i?`${r(i,"hour")} ${r(n,"minute")}`:r(Math.max(n,1),"minute")}function ie(a,t){if(t==null)return"";let e=["byte","kilobyte","megabyte","gigabyte","terabyte","petabyte"],s=t,i=0;for(;s>=1e3&&i<e.length-1;)s/=1e3,i+=1;return new Intl.NumberFormat(a,{style:"unit",unit:e[i],unitDisplay:"short",maximumFractionDigits:s<10?1:0}).format(s)}function ke(a){try{return new URL(a).host}catch{return a}}var Pe={no_entry:"Choose a HAarr application in the card options.",not_loaded:"{name} is not available. Check the integration.",error:"Could not read {name}: {error}",loading:"Loading\u2026",unavailable:"The application does not answer: the lists may be out of date.",active:"Active",failing:"Failing",health:"Health",health_ok:"OK",health_problems:"{count} problem(s)",failing_title:"Failing indexers",failing_none:"No failing indexer.",disabled_till:"disabled {when}",unadded_title:"Public indexers not added",unadded_none:"No public indexer waiting.",col_indexer:"Indexer",col_language:"Language",col_protocol:"Protocol",col_site:"Site",add:"Add",add_confirm:"Add {name} to Prowlarr?",add_yes:"Add",add_no:"Cancel",add_done:"{name} added to Prowlarr.",add_failed:"{name} was not added: {error}",test_all:"Test all",refresh:"Refresh",rss_sync:"RSS sync",search:"Search",upcoming_title:"Upcoming",upcoming_none:"No episode announced.",announced:"{count} announced",queue_title:"Downloading",queue_none:"Nothing downloading.",left:"{time} left",wanted_title:"Missing",wanted_none:"No missing episode.",missing:"{count} missing",health_title:"Health",health_none:"No problem reported.",disk_title:"Free space",disk_free:"{free} free",series_count:"{count} series",movies_count:"{count} movies",upcoming_movies_none:"No release announced.",release_cinema:"In cinemas",release_digital:"Digital",release_physical:"Physical",wanted_movies_none:"No missing movie.",show_more:"Show {count} more",show_less:"Show less",more_info:"More info",today:"today",ed_entries:"Applications (one tab each)",ed_title:"Title (optional)",ed_sections:"Sections, in order",ed_max_items:"Rows per list",ed_show_posters:"Show posters",sec_indexers:"Prowlarr: indexers",sec_unadded:"Prowlarr: public indexers not added",sec_upcoming:"Sonarr, Radarr: upcoming",sec_queue:"Sonarr, Radarr: downloading",sec_wanted:"Sonarr, Radarr: missing",sec_health:"Health and free space"},Ve={no_entry:"Choisissez une application HAarr dans les options de la carte.",not_loaded:"{name} n'est pas disponible. V\xE9rifiez l'int\xE9gration.",error:"Lecture de {name} impossible : {error}",loading:"Chargement\u2026",unavailable:"L'application ne r\xE9pond pas : les listes ne sont peut-\xEAtre pas \xE0 jour.",active:"Actifs",failing:"En \xE9chec",health:"Sant\xE9",health_ok:"OK",health_problems:"{count} probl\xE8me(s)",failing_title:"Indexeurs en \xE9chec",failing_none:"Aucun indexeur en \xE9chec.",disabled_till:"d\xE9sactiv\xE9 {when}",unadded_title:"Indexeurs publics non ajout\xE9s",unadded_none:"Aucun indexeur public en attente.",col_indexer:"Indexeur",col_language:"Langue",col_protocol:"Protocole",col_site:"Site",add:"Ajouter",add_confirm:"Ajouter {name} \xE0 Prowlarr ?",add_yes:"Ajouter",add_no:"Annuler",add_done:"{name} ajout\xE9 \xE0 Prowlarr.",add_failed:"{name} n'a pas \xE9t\xE9 ajout\xE9 : {error}",test_all:"Tester tous",refresh:"Relire",rss_sync:"Synchro RSS",search:"Rechercher",upcoming_title:"\xC0 venir",upcoming_none:"Aucun \xE9pisode annonc\xE9.",announced:"{count} annonc\xE9(s)",queue_title:"En t\xE9l\xE9chargement",queue_none:"Aucun t\xE9l\xE9chargement en cours.",left:"reste {time}",wanted_title:"Manquants",wanted_none:"Aucun \xE9pisode manquant.",missing:"{count} manquant(s)",health_title:"Sant\xE9",health_none:"Aucun probl\xE8me signal\xE9.",disk_title:"Espace libre",disk_free:"{free} libres",series_count:"{count} s\xE9ries",movies_count:"{count} films",upcoming_movies_none:"Aucune sortie annonc\xE9e.",release_cinema:"Au cin\xE9ma",release_digital:"Num\xE9rique",release_physical:"Physique",wanted_movies_none:"Aucun film manquant.",show_more:"Afficher {count} de plus",show_less:"Afficher moins",more_info:"En savoir plus",today:"aujourd'hui",ed_entries:"Applications (un onglet chacune)",ed_title:"Titre (facultatif)",ed_sections:"Sections, dans l'ordre",ed_max_items:"Lignes par liste",ed_show_posters:"Afficher les affiches",sec_indexers:"Prowlarr : indexeurs",sec_unadded:"Prowlarr : indexeurs publics non ajout\xE9s",sec_upcoming:"Sonarr, Radarr : \xE0 venir",sec_queue:"Sonarr, Radarr : en t\xE9l\xE9chargement",sec_wanted:"Sonarr, Radarr : manquants",sec_health:"Sant\xE9 et espace libre"},ne={en:Pe,fr:Ve};function L(a){return a?.locale?.language??a?.language??"en"}function N(a,t,e={}){return(ne[a.split("-")[0]]??Pe)[t].replace(/\{(\w+)\}/g,(i,n)=>n in e?String(e[n]):`{${n}}`)}var Ne=["indexers","unadded","upcoming","queue","wanted","health"];function Ye(a,t){return[{name:"entries",selector:{select:{multiple:!0,reorder:!0,mode:"list",options:t.map(e=>({value:e.entry_id,label:`${e.title} (${e.app_type})`}))}}},{name:"title",selector:{text:{}}},{name:"sections",selector:{select:{multiple:!0,reorder:!0,mode:"list",options:Ne.map(e=>({value:e,label:N(a,`sec_${e}`)}))}}},{name:"max_items",selector:{number:{min:1,max:100,mode:"box"}}},{name:"show_posters",selector:{boolean:{}}}]}var Qe={entries:"ed_entries",title:"ed_title",sections:"ed_sections",max_items:"ed_max_items",show_posters:"ed_show_posters"},re=class extends _{constructor(){super(...arguments);this._entries=[];this._loaded=!1}static{this.properties={hass:{attribute:!1},_config:{state:!0},_entries:{state:!0}}}setConfig(e){let{entry:s,...i}=e;this._config={...i,entries:i.entries?.length?i.entries:s?[s]:[]}}willUpdate(){this.hass&&!this._loaded&&(this._loaded=!0,this.hass.callWS({type:"haarr/entries"}).then(e=>{this._entries=e}).catch(()=>{this._entries=[]}))}render(){if(!this.hass||!this._config)return l;let e=L(this.hass),s={show_posters:!0,sections:Ne,max_items:10,...this._config};return o`<ha-form
      .hass=${this.hass}
      .data=${s}
      .schema=${Ye(e,this._entries)}
      .computeLabel=${i=>N(e,Qe[i.name])}
      @value-changed=${this._changed}
    ></ha-form>`}_changed(e){e.stopPropagation();let s={...e.detail.value};s.title||delete s.title,this._config=s,this.dispatchEvent(new CustomEvent("config-changed",{detail:{config:s},bubbles:!0,composed:!0}))}};customElements.get("haarr-card-editor")||customElements.define("haarr-card-editor",re);var Je="0.5.0",Ge=5*6e4,De=10,Xe={prowlarr:["indexers","unadded","health"],sonarr:["upcoming","queue","wanted","health"],radarr:["upcoming","queue","wanted","health"]},ae=["indexers","unadded","upcoming","queue","wanted","health"],Ze={prowlarr:"mdi:magnify-scan",sonarr:"mdi:television-classic",radarr:"mdi:filmstrip"};function oe(a){return a.year?`${a.title} (${a.year})`:a.title}function q(a){return a.entries?.length?a.entries:a.entry?[a.entry]:[]}var le=class extends _{constructor(){super(...arguments);this._tabs={};this._selected=0;this._expanded=new Set;this._busy=new Set;this._notices={};this._signature="";this._fetching=new Set}static{this.properties={hass:{attribute:!1},_config:{state:!0},_tabs:{state:!0},_selected:{state:!0},_expanded:{state:!0},_busy:{state:!0},_confirm:{state:!0},_notices:{state:!0}}}static getConfigElement(){return document.createElement("haarr-card-editor")}static async getStubConfig(e){try{return{entries:(await e.callWS({type:"haarr/entries"})).map(i=>i.entry_id)}}catch{return{entries:[]}}}setConfig(e){if(!e)throw new Error("Invalid configuration");if(e.sections?.some(s=>!ae.includes(s)))throw new Error(`sections: use ${ae.join(", ")}`);this._config={...e},this._tabs={},this._signature="",this._selected>=q(this._config).length&&(this._selected=0),this.hass&&this._refreshIfNeeded(!0)}getCardSize(){return 8}getGridOptions(){return{columns:12,min_columns:6}}connectedCallback(){super.connectedCallback(),this._timer=window.setInterval(()=>this._refreshIfNeeded(!0),Ge)}disconnectedCallback(){super.disconnectedCallback(),window.clearInterval(this._timer)}willUpdate(e){e.has("hass")&&this._refreshIfNeeded(!1)}get _lang(){return L(this.hass)}_t(e,s){return N(this._lang,e,s)}_computeSignature(){if(!this.hass||!this._config)return"";let e=[];for(let s of q(this._config)){let i=this._tabs[s]?.data?.entities??{};for(let n of Object.values(i)){let r=this.hass.states[n];r&&e.push(`${n}:${r.last_updated}`)}}return e.join("|")}_refreshIfNeeded(e){if(!this.hass||!this._config)return;let s=q(this._config),i=this._computeSignature(),n=s.some(r=>!this._tabs[r]);if(!(!e&&!n&&i===this._signature)){this._signature=i;for(let r of s)this._fetch(r)}}async _fetch(e){if(!(!this.hass||this._fetching.has(e))){this._fetching.add(e);try{let s=await this.hass.callWS({type:"haarr/card_data",entry_id:e});this._tabs={...this._tabs,[e]:{data:s}},this._signature=this._computeSignature()}catch(s){let i=s?.message??String(s);this._tabs={...this._tabs,[e]:{...this._tabs[e],error:i}}}finally{this._fetching.delete(e)}}}async _press(e,s){let i=e.entities[`button.${s}`];if(!this.hass||!i)return;let n=`${e.entry_id}:${s}`;this._busy=new Set([...this._busy,n]);try{await this.hass.callService("button","press",{entity_id:i}),await this._fetch(e.entry_id)}finally{let r=new Set(this._busy);r.delete(n),this._busy=r}}async _addIndexer(e,s){if(!this.hass)return;let i=s.definition_name||s.name,n=`${e.entry_id}:add:${i}`;this._confirm=void 0,this._busy=new Set([...this._busy,n]);try{await this.hass.callService("haarr","add_indexer",{config_entry_id:e.entry_id,name:i}),this._notices={...this._notices,[e.entry_id]:{ok:!0,text:this._t("add_done",{name:s.name})}},await this._fetch(e.entry_id)}catch(r){let c=r?.message??String(r);this._notices={...this._notices,[e.entry_id]:{ok:!1,text:this._t("add_failed",{name:s.name,error:c})}}}finally{let r=new Set(this._busy);r.delete(n),this._busy=r}}_addCell(e,s){if(!this.hass?.user?.is_admin)return l;let i=s.definition_name||s.name,n=`${e.entry_id}:${i}`;return this._busy.has(`${e.entry_id}:add:${i}`)?o`<td class="add"><ha-icon icon="mdi:loading"></ha-icon></td>`:this._confirm===n?o`<td class="add confirm">
        <span>${this._t("add_confirm",{name:s.name})}</span>
        <button class="link" @click=${()=>this._addIndexer(e,s)}>
          ${this._t("add_yes")}
        </button>
        <button class="link muted" @click=${()=>this._confirm=void 0}>
          ${this._t("add_no")}
        </button>
      </td>`:o`<td class="add">
      <button class="link" @click=${()=>this._confirm=n}>${this._t("add")}</button>
    </td>`}_moreInfo(e){e&&this.dispatchEvent(new CustomEvent("hass-more-info",{detail:{entityId:e},bubbles:!0,composed:!0}))}_sections(e){let s=Xe[e]??["health"];return(this._config?.sections?.length?this._config.sections:ae).filter(n=>s.includes(n))}get _maxItems(){let e=Number(this._config?.max_items??De);return Number.isFinite(e)&&e>0?Math.floor(e):De}_shown(e,s){return this._expanded.has(e)?s:s.slice(0,this._maxItems)}_toggle(e,s){let i=s-this._maxItems;if(i<=0)return l;let n=this._expanded.has(e);return o`<button class="link more" @click=${()=>{let c=new Set(this._expanded);n?c.delete(e):c.add(e),this._expanded=c}}>
      ${n?this._t("show_less"):this._t("show_more",{count:i})}
    </button>`}_limited(e,s,i){return o`${this._shown(e,s).map(i)}${this._toggle(e,s.length)}`}_action(e,s,i,n){if(!e.entities[`button.${s}`])return l;let r=this._busy.has(`${e.entry_id}:${s}`);return o`<button
      class="action"
      ?disabled=${r}
      @click=${()=>this._press(e,s)}
    >
      <ha-icon .icon=${r?"mdi:loading":n}></ha-icon>${this._t(i)}
    </button>`}_empty(e){return o`<div class="empty">${this._t(e)}</div>`}_prowlarrIndexers(e,s){let i=s.failing??[],n=e.health.length,r=(c,d,u,p)=>o`<button
      class="pill ${u}"
      @click=${()=>this._moreInfo(e.entities[p])}
    >
      <span class="value">${d}</span><span class="label">${this._t(c)}</span>
    </button>`;return o`<section>
      <div class="pills">
        ${r("active",s.active===null?"\u2013":`${s.active}/${s.total}`,"ok","sensor.active_indexers")}
        ${r("failing",s.failing===null?"\u2013":String(i.length),i.length?"warn":"ok","sensor.failing_indexers")}
        ${r("health",n?this._t("health_problems",{count:n}):this._t("health_ok"),n?"error":"ok","binary_sensor.health")}
      </div>
      ${i.length?o`<h3>${this._t("failing_title")}</h3>
            ${this._limited(`${e.entry_id}:failing`,i,c=>o`<div class="row">
                <ha-icon class="warn" icon="mdi:alert-circle-outline"></ha-icon>
                <div class="main"><div class="name">${c.name}</div></div>
                <div class="side" title=${O(this._lang,c.disabled_till)}>
                  ${this._t("disabled_till",{when:Re(this._lang,c.disabled_till)})}
                </div>
              </div>`)}`:l}
    </section>`}_prowlarrUnadded(e,s){let i=s.unadded??[],n=this._notices[e.entry_id];return o`<section>
      <h3>
        ${this._t("unadded_title")}
        ${s.unadded?o`<span class="count">${i.length}</span>`:l}
      </h3>
      ${n?o`<div class="notice ${n.ok?"ok":"warn"}">${n.text}</div>`:l}
      ${i.length?o`<table>
            <thead>
              <tr>
                <th>${this._t("col_indexer")}</th>
                <th>${this._t("col_language")}</th>
                <th class="narrow">${this._t("col_protocol")}</th>
                <th>${this._t("col_site")}</th>
                ${this.hass?.user?.is_admin?o`<th></th>`:l}
              </tr>
            </thead>
            <tbody>
              ${this._shown(`${e.entry_id}:unadded`,i).map(r=>o`<tr>
                  <td>${r.name}</td>
                  <td>${r.language}</td>
                  <td class="narrow">${r.protocol}</td>
                  <td>
                    <a href=${r.url} target="_blank" rel="noreferrer">${ke(r.url)}</a>
                  </td>
                  ${this._addCell(e,r)}
                </tr>`)}
            </tbody>
          </table>
          ${this._toggle(`${e.entry_id}:unadded`,i.length)}`:this._empty("unadded_none")}
    </section>`}_sonarrUpcoming(e,s){let i=s.upcoming??[],n=this._config?.show_posters!==!1;return o`<section>
      <h3>
        ${this._t("upcoming_title")}
        ${s.upcoming?o`<span class="count">${i.length}</span>`:l}
      </h3>
      ${i.length?this._limited(`${e.entry_id}:upcoming`,i,r=>o`<div class="row">
              ${n?this._poster(r.poster,"mdi:television"):l}
              <div class="main">
                <div class="name">${r.series}</div>
                <div class="sub">
                  ${r.next_episode}${r.title?o` · ${r.title}`:l}
                </div>
              </div>
              <div class="side">
                <div title=${O(this._lang,r.air_date??r.date)}>
                  ${se(this._lang,r.date)}
                </div>
                <div class="sub">${this._t("announced",{count:r.episodes})}</div>
              </div>
            </div>`):this._empty("upcoming_none")}
    </section>`}_sonarrQueue(e,s){let i=s.queue??[];return o`<section>
      <h3>
        ${this._t("queue_title")}
        ${s.queue_total!==null?o`<span class="count">${s.queue_total}</span>`:l}
      </h3>
      ${i.length?this._limited(`${e.entry_id}:queue`,i,n=>o`<div class="row queue">
              <div class="main">
                <div class="name">
                  ${n.series??n.title}${n.episode?o` ${n.episode}`:l}
                </div>
                ${this._progress(n.progress,n.time_left,n.status)}
              </div>
            </div>`):this._empty("queue_none")}
    </section>`}_sonarrWanted(e,s){let i=s.wanted??[];return o`<section>
      <h3>
        ${this._t("wanted_title")}
        ${s.wanted_total!==null?o`<span class="count">${s.wanted_total}</span>`:l}
        <span class="spacer"></span>
        ${i.length?this._action(e,"search_missing","search","mdi:magnify"):l}
      </h3>
      ${i.length?this._limited(`${e.entry_id}:wanted`,i,n=>o`<div class="row">
              <div class="main">
                <div class="name">${n.series}</div>
                <div class="chips">
                  ${n.episodes.slice(0,3).map(r=>o`<span class="chip">${r}</span>`)}
                  ${n.episodes.length>3?o`<span class="sub">…</span>`:l}
                </div>
              </div>
              <div class="side">${this._t("missing",{count:n.missing})}</div>
            </div>`):this._empty("wanted_none")}
    </section>`}_radarrUpcoming(e,s){let i=s.upcoming??[],n=this._config?.show_posters!==!1;return o`<section>
      <h3>
        ${this._t("upcoming_title")}
        ${s.upcoming?o`<span class="count">${i.length}</span>`:l}
      </h3>
      ${i.length?this._limited(`${e.entry_id}:upcoming`,i,r=>o`<div class="row">
              ${n?this._poster(r.poster,"mdi:filmstrip"):l}
              <div class="main">
                <div class="name">${oe(r)}</div>
                <div class="sub">${this._releaseType(r.release_type)}</div>
              </div>
              <div class="side" title=${O(this._lang,r.date)}>
                ${se(this._lang,r.date)}
              </div>
            </div>`):this._empty("upcoming_movies_none")}
    </section>`}_radarrQueue(e,s){let i=s.queue??[];return o`<section>
      <h3>
        ${this._t("queue_title")}
        ${s.queue_total!==null?o`<span class="count">${s.queue_total}</span>`:l}
      </h3>
      ${i.length?this._limited(`${e.entry_id}:queue`,i,n=>o`<div class="row queue">
              <div class="main">
                <div class="name">
                  ${n.movie?oe({title:n.movie,year:n.year}):n.title}
                </div>
                ${this._progress(n.progress,n.time_left,n.status)}
              </div>
            </div>`):this._empty("queue_none")}
    </section>`}_radarrWanted(e,s){let i=s.wanted??[];return o`<section>
      <h3>
        ${this._t("wanted_title")}
        ${s.wanted_total!==null?o`<span class="count">${s.wanted_total}</span>`:l}
        <span class="spacer"></span>
        ${i.length?this._action(e,"search_missing","search","mdi:magnify"):l}
      </h3>
      ${i.length?this._limited(`${e.entry_id}:wanted`,i,n=>o`<div class="row">
              <div class="main"><div class="name">${oe(n)}</div></div>
            </div>`):this._empty("wanted_movies_none")}
    </section>`}_releaseType(e){let s=`release_${e}`;return s in ne.en?this._t(s):e}_poster(e,s){return e?o`<img
          class="poster"
          src=${e}
          alt=""
          loading="lazy"
          @error=${i=>{i.target.style.visibility="hidden"}}
        />`:o`<div class="poster none"><ha-icon .icon=${s}></ha-icon></div>`}_progress(e,s,i){return o`<div class="bar" role="progressbar" aria-valuenow=${e}
        aria-valuemin="0" aria-valuemax="100">
        <div style="width: ${Math.min(Math.max(e,0),100)}%"></div>
      </div>
      <div class="sub">
        ${Math.round(e)} %
        ${s?o` · ${this._t("left",{time:Te(this._lang,s)})}`:l}
        ${i?o` · ${i}`:l}
      </div>`}_health(e){let s=e.sonarr?.disk_space??e.radarr?.disk_space??[];return o`<section class="footer">
      ${e.health.length?e.health.map(i=>o`<div class="row">
              <ha-icon
                class=${i.type==="error"?"error":"warn"}
                icon="mdi:alert-outline"
              ></ha-icon>
              <div class="main">
                <div>${i.message}</div>
                ${i.source?o`<div class="sub">${i.source}</div>`:l}
              </div>
              ${i.wiki_url?o`<a class="side" href=${i.wiki_url} target="_blank" rel="noreferrer"
                    >${this._t("more_info")}</a
                  >`:l}
            </div>`):o`<div class="healthy">
            <ha-icon icon="mdi:check-circle-outline"></ha-icon>${this._t("health_none")}
            ${e.sonarr?.series_count!=null?o`<span class="sub"
                  >· ${this._t("series_count",{count:e.sonarr.series_count})}</span
                >`:l}
            ${e.radarr?.movies_count!=null?o`<span class="sub"
                  >· ${this._t("movies_count",{count:e.radarr.movies_count})}</span
                >`:l}
          </div>`}
      ${s.map(i=>o`<div class="disk">
          <div class="disk-head">
            <span>${i.path}</span>
            <span class="sub">
              ${i.free!==null?this._t("disk_free",{free:ie(this._lang,i.free)}):""}
              ${i.total?o` / ${ie(this._lang,i.total)}`:l}
            </span>
          </div>
          ${i.free_percent!==null?o`<div class="bar ${i.free_percent<10?"low":""}">
                <div style="width: ${100-i.free_percent}%"></div>
              </div>`:l}
        </div>`)}
    </section>`}_renderSection(e,s){let i=s.prowlarr,n=s.sonarr,r=s.radarr;switch(e){case"indexers":return i?this._prowlarrIndexers(s,i):l;case"unadded":return i?this._prowlarrUnadded(s,i):l;case"upcoming":return r?this._radarrUpcoming(s,r):n?this._sonarrUpcoming(s,n):l;case"queue":return r?this._radarrQueue(s,r):n?this._sonarrQueue(s,n):l;case"wanted":return r?this._radarrWanted(s,r):n?this._sonarrWanted(s,n):l;case"health":return this._health(s)}}_renderTab(e){let s=this._tabs[e];if(!s?.data)return s?.error?o`<div class="message error">
          ${this._t("error",{name:e,error:s.error})}
        </div>`:o`<div class="message">${this._t("loading")}</div>`;let i=s.data;return o`
      ${!i.available||s.error?o`<div class="message warn">${s.error??this._t("unavailable")}</div>`:l}
      ${this._sections(i.app_type).map(n=>this._renderSection(n,i))}
      <div class="actions">
        ${i.app_type==="prowlarr"?this._action(i,"test_all_indexers","test_all","mdi:check-network-outline"):l}
        ${i.app_type==="sonarr"||i.app_type==="radarr"?this._action(i,"rss_sync","rss_sync","mdi:rss"):l}
        ${this._action(i,"refresh","refresh","mdi:refresh")}
      </div>
    `}render(){if(!this._config||!this.hass)return o``;let e=q(this._config);if(!e.length)return o`<ha-card><div class="message">${this._t("no_entry")}</div></ha-card>`;let s=e[Math.min(this._selected,e.length-1)];return o`<ha-card>
      ${this._config.title?o`<h1 class="title">${this._config.title}</h1>`:l}
      ${e.length>1?o`<div class="tabs" role="tablist">
            ${e.map((i,n)=>{let r=this._tabs[i]?.data,c=r?r.health.length:0;return o`<button
                role="tab"
                class="tab ${i===s?"selected":""}"
                aria-selected=${i===s}
                @click=${()=>{this._selected=n}}
              >
                <ha-icon .icon=${Ze[r?.app_type??""]??"mdi:application"}></ha-icon>
                <span>${r?.title??"\u2026"}</span>
                ${c?o`<span class="dot"></span>`:l}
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
  `}};customElements.get("haarr-card")||(customElements.define("haarr-card",le),(window.customCards??=[]).push({type:"haarr-card",name:"HAarr",description:"Prowlarr, Sonarr and Radarr: indexers, upcoming episodes and movies, downloads, missing.",preview:!1,documentationURL:"https://github.com/lunarok/ha-haarr/blob/main/docs/en/card.md"}),console.info(`%c HAARR-CARD %c ${Je} `,"color: white; background: #3f51b5",""));export{ae as ALL_SECTIONS,Xe as APP_SECTIONS,Je as CARD_VERSION,le as HaarrCard,q as configEntries,oe as movieLabel};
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

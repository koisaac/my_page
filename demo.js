const products = [
  {
    "goods_id": 1,
    "goods_name": "SSD",
    "price": 100000,
    "popularity": 95
  },
  {
    "goods_id": 2,
    "goods_name": "HDD",
    "price": 50000,
    "popularity": 60
  },
  {
    "goods_id": 3,
    "goods_name": "RAM",
    "price": 80000,
    "popularity": 88
  },
  {
    "goods_id": 4,
    "goods_name": "CPU",
    "price": 300000,
    "popularity": 75
  },
  {
    "goods_id": 5,
    "goods_name": "GPU",
    "price": 500000,
    "popularity": 92
  },
  {
    "goods_id": 6,
    "goods_name": "monitor",
    "price": 100000,
    "popularity": 70
  },
  {
    "goods_id": 7,
    "goods_name": "keyboard",
    "price": 50000,
    "popularity": 85
  },
  {
    "goods_id": 8,
    "goods_name": "mouse",
    "price": 30000,
    "popularity": 85
  },
  {
    "goods_id": 9,
    "goods_name": "gaming mouse",
    "price": 60000,
    "popularity": 90
  },
  {
    "goods_id": 10,
    "goods_name": "mechanical keyboard",
    "price": 120000,
    "popularity": 82
  },
  {
    "goods_id": 11,
    "goods_name": "webcam",
    "price": 45000,
    "popularity": 55
  },
  {
    "goods_id": 12,
    "goods_name": "headset",
    "price": 70000,
    "popularity": 78
  },
  {
    "goods_id": 13,
    "goods_name": "USB hub",
    "price": 20000,
    "popularity": 40
  },
  {
    "goods_id": 14,
    "goods_name": "external SSD",
    "price": 130000,
    "popularity": 87
  },
  {
    "goods_id": 15,
    "goods_name": "router",
    "price": 90000,
    "popularity": 65
  },
  {
    "goods_id": 16,
    "goods_name": "power supply",
    "price": 110000,
    "popularity": 72
  },
  {
    "goods_id": 17,
    "goods_name": "motherboard",
    "price": 250000,
    "popularity": 68
  },
  {
    "goods_id": 18,
    "goods_name": "laptop stand",
    "price": 35000,
    "popularity": 50
  },
  {
    "goods_id": 19,
    "goods_name": "HDMI cable",
    "price": 10000,
    "popularity": 45
  },
  {
    "goods_id": 20,
    "goods_name": "mouse pad",
    "price": 15000,
    "popularity": 62
  }
];
const el=id=>document.getElementById(id), basket=new Map();
const money=n=>'₩'+n.toLocaleString('en-US');
function catalog(){
 const key=el('sort').value;
 const found=products.filter(p=>p.goods_name.toLowerCase().includes(el('query').value.toLowerCase().trim()));
 found.sort((a,b)=>key==='goods_name'?a[key].localeCompare(b[key]):key==='price'?a.price-b.price:b.popularity-a.popularity);
 el('list').innerHTML=found.map(p=>`<div class="row"><span>#${p.goods_id}　${p.goods_name}${key==='popularity'?' ('+p.popularity+')':''}</span><span>${money(p.price)}</span><button data-id="${p.goods_id}" aria-label="Add ${p.goods_name}">+ Add</button></div>`).join('')||'No matches. Try another name.';
}
let total;
function cart(){
 total=0;
 el('cart').innerHTML=Array.from(basket,([p,n])=>{
  total+=p.price*n;
  return `<div class="row"><span>${p.goods_name} × ${n}</span>${money(p.price*n)} <button data-id="${p.goods_id}" data-minus="1" aria-label="Remove one ${p.goods_name}">−</button><button data-id="${p.goods_id}" aria-label="Increase ${p.goods_name}">+</button></div>`;
 }).join('')||'Your cart is empty.';
 el('total').textContent='Total '+money(total);
 el('checkout').disabled=!basket.size;
}
el('demo').onclick=({target})=>{
 const p=products.find(p=>p.goods_id===Number(target.dataset.id));
 if(!p)return;
 const n=(basket.get(p)||0)+(target.dataset.minus?-1:1);
 if(n)basket.set(p,n);else basket.delete(p);
 cart();
};
el('query').oninput=el('sort').onchange=catalog;
el('checkout').onclick=()=>{
 el('result').textContent='Latest order · In transit\n'+Array.from(basket,([p,n])=>p.goods_name+' × '+n).join(', ')+' · '+money(total);
 basket.clear();cart();
};
el('reset').onclick=()=>{
 el('query').value='mouse';el('sort').selectedIndex=0;basket.clear();el('result').textContent='';catalog();cart();
};
catalog();cart();

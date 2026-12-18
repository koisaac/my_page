"""Run with Python 3 from the project directory."""
from pathlib import Path
import json
# Load the original definitions without starting the interactive menu.
app = {}
exec(Path('main.py').read_text(encoding='utf8').rsplit('while True:',1)[0],app)
def request(method,path,**body):
    return app['fetch']('/'+path,{'HTTP_Method':method,'body':body})
assert request('POST','add_cart',item_id=8,item_num=1)['status']==401
assert request('POST','login',id='test1',password='wrong')['status']==401
assert request('POST','login',id='test1',password='12345678')['status']==200
matches=sorted(request('GET','goods_list',surch_key='MoUsE'),key=lambda p:p['price'])
assert [p['goods_id'] for p in matches]==[20,8,9]
assert request('POST','add_cart',item_id=matches[0]['goods_id'],item_num=1)['status']==200
cart=app['server']['database']['user_list'][0]['cart']
i=len(cart)-1
assert cart[i]['goods_name']=='mouse pad'
request('PATCH','cart_list',item_index=i,new_num=2)
assert cart[i]['num']*cart[i]['price']==30000
request('POST','add_order',orders=[dict(cart[i],status='In transit')])
request('DELETE','cart_list',item_index=[i])
assert len(app['server']['database']['user_list'][0]['cart'])==i
assert request('GET','order_list')['order'][-1]==dict(goods_name='mouse pad',num=2,price=15000,status='In transit')
print('All checks passed.')

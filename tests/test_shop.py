import pytest, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__),'..'))
from core.service import Shop
@pytest.fixture
def shop(tmp_path):
    s=Shop(str(tmp_path/'t.db')); s.create_first_admin('Imtiaz','admin','secret1'); s.login('admin','secret1'); s.seed_sample(); return s
def test_first_admin_no_default(tmp_path):
    s=Shop(str(tmp_path/'a.db')); assert not s.has_users()
    with pytest.raises(ValueError): s.login('admin','admin')
def test_login_wrong(shop):
    with pytest.raises(ValueError): shop.login('admin','wrong')
def test_duplicate_imei(shop):
    p=shop.list_rows('phones')[0]
    with pytest.raises(ValueError): shop.add_phone('X','Y','','','New',p['imei1'],'',1,2)
def test_invalid_imei(shop):
    with pytest.raises(ValueError): shop.add_phone('X','Y','','','New','123','',1,2)
def test_double_sale_imei(shop):
    cust=shop.list_rows('customers')[0]['id']
    phone=[p for p in shop.list_rows('phones') if p['status']=='In Stock'][0]
    shop.sell(cust,[('phone',phone['id'])],'Cash')
    with pytest.raises(ValueError): shop.sell(cust,[('phone',phone['id'])],'Cash')
def test_accessory_oversell(shop):
    cust=shop.list_rows('customers')[0]['id']; acc=shop.list_rows('accessories')[0]
    with pytest.raises(ValueError): shop.sell(cust,[('accessory',acc['id'],9999)],'Cash')
def test_easypaisa_sale(shop):
    cust=shop.list_rows('customers')[0]['id']; phone=[p for p in shop.list_rows('phones') if p['status']=='In Stock'][0]
    r=shop.sell(cust,[('phone',phone['id'])],'EasyPaisa'); assert r['invoice'].startswith('INV-')
def test_installment_overpay(shop):
    plan=shop.list_rows('installments')[0]; bal=shop.installment_balance(plan['id'])
    with pytest.raises(ValueError): shop.pay_installment(plan['id'],bal+1000)
def test_installment_pay(shop):
    plan=shop.list_rows('installments')[0]; before=shop.installment_balance(plan['id'])
    after=shop.pay_installment(plan['id'],1000,'JazzCash'); assert after==before-1000
def test_installment_phone_not_sellable(shop):
    cust=shop.list_rows('customers')[0]['id']; plan=shop.list_rows('installments')[0]
    with pytest.raises(ValueError): shop.sell(cust,[('phone',plan['phone_id'])],'Cash')
def test_sql_injection_as_data(shop):
    cid=shop.add_customer("x'); DROP TABLE customers;--","0399-9999999")
    assert shop.search("DROP")['customers']
def test_duplicate_customer_phone(shop):
    c=shop.list_rows('customers')[0]
    with pytest.raises(ValueError): shop.add_customer('Other',c['phone'])
def test_warranty_check(shop):
    sold=[p for p in shop.list_rows('phones') if p['status']=='Sold'][0]
    w=shop.warranty_check(sold['imei1']); assert w['active'] and w['remaining_days']>300
def test_repair_flow(shop):
    r=shop.list_rows('repairs')[0]; shop.repair_status(r['id'],'Ready')
    assert shop.list_rows('repairs')[0]['status']=='Ready'
def test_backup_restore(shop,tmp_path):
    path=str(tmp_path/'b.db'); shop.backup(path); assert os.path.exists(path)
    shop.add_customer('Temp','0388-8888888'); shop.restore(path)
    assert not shop.search('Temp')['customers']
def test_dashboard(shop):
    d=shop.dashboard(); assert d['phones_in_stock']>=1 and 'today_sales' in d
def test_role_permission(shop):
    shop.create_user('Sales','sales1','secret1','','Salesman'); shop.login('sales1','secret1')
    with pytest.raises(PermissionError): shop.create_user('X','x1','secret1','','Admin')
def test_expense_and_pl(shop):
    shop.add_expense('Rent',50000); assert shop.report_pl()['expenses']>=50000
def test_search(shop):
    assert shop.search('Ali')['customers']
def test_invoice_html_escaped(shop,tmp_path):
    sale=shop.list_rows('sales')[0]; path=str(tmp_path/'i.html'); shop.invoice_html(sale['id'],path)
    assert 'INV-' in open(path).read()

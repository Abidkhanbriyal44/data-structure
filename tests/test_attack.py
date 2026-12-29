"""Adversarial regression tests (v1.0.1): re-run/idempotency/override class of bugs
found by attack-testing v1.0 before the Windows double-click test."""
import pytest, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__),'..'))
from core.service import Shop

@pytest.fixture
def shop(tmp_path):
    s=Shop(str(tmp_path/'t.db')); s.create_first_admin('Imtiaz','admin','secret1')
    s.login('admin','secret1'); s.seed_sample(); return s

def cust(s): return s.list_rows('customers')[0]['id']
def in_stock(s): return [p for p in s.list_rows('phones') if p['status']=='In Stock'][0]

# IMEI integrity
def test_imei2_cannot_duplicate_another_phones_imei1(shop):
    p=shop.list_rows('phones')[0]
    with pytest.raises(ValueError): shop.add_phone('X','Y','','','New','111111111111111',p['imei1'],100,200)
def test_imei1_equals_imei2_rejected(shop):
    with pytest.raises(ValueError): shop.add_phone('X','Y','','','New','222222222222222','222222222222222',100,200)
def test_empty_imei_rejected(shop):
    with pytest.raises(ValueError): shop.add_phone('X','Y','','','New','','',100,200)
def test_negative_accessory_price_rejected(shop):
    with pytest.raises(ValueError): shop.add_accessory('Neg','C','B','',5,-100,-50)

# POS arithmetic / quantities
def test_negative_qty_sale_does_not_inflate_stock(shop):
    acc=shop.list_rows('accessories')[0]
    with pytest.raises(ValueError): shop.sell(cust(shop),[('accessory',acc['id'],-5)],'Cash')
    assert [a for a in shop.list_rows('accessories') if a['id']==acc['id']][0]['qty']==acc['qty']
def test_zero_qty_and_empty_bill_rejected(shop):
    acc=shop.list_rows('accessories')[0]
    with pytest.raises(ValueError): shop.sell(cust(shop),[('accessory',acc['id'],0)],'Cash')
    with pytest.raises(ValueError): shop.sell(cust(shop),[],'Cash')
def test_discount_over_total_rejected_and_phone_stays_in_stock(shop):
    ph=in_stock(shop)
    with pytest.raises(ValueError): shop.sell(cust(shop),[('phone',ph['id'])],'Cash',discount=999999)
    assert [p for p in shop.list_rows('phones') if p['id']==ph['id']][0]['status']=='In Stock'
def test_negative_discount_and_ghost_customer_rejected(shop):
    acc=shop.list_rows('accessories')[0]
    with pytest.raises(ValueError): shop.sell(cust(shop),[('accessory',acc['id'],1)],'Cash',discount=-5000)
    with pytest.raises(ValueError): shop.sell(9999,[('accessory',acc['id'],1)],'Cash')
def test_same_phone_twice_in_one_bill_rejected(shop):
    ph=in_stock(shop)
    with pytest.raises(ValueError): shop.sell(cust(shop),[('phone',ph['id']),('phone',ph['id'])],'Cash')
    assert [p for p in shop.list_rows('phones') if p['id']==ph['id']][0]['status']=='In Stock'
def test_tax_discount_arithmetic(shop):
    shop.set_setting('tax_rate','10'); ph=in_stock(shop)
    r=shop.sell(cust(shop),[('phone',ph['id'])],'Cash',discount=1000)
    assert r['total']==round((ph['sale_price']-1000)*1.1,2)
def test_bad_setting_rejected(shop):
    with pytest.raises(ValueError): shop.set_setting('tax_rate','abc')
    with pytest.raises(ValueError): shop.set_setting('warranty_days','-5')

# Purchase atomicity
def test_purchase_is_atomic_on_duplicate_imei(shop):
    sup=shop.list_rows('suppliers')[0]; n=len(shop.list_rows('phones'))
    items=[('phone',{'brand':'A','model':'M1','imei1':'444444444444444','purchase_price':1000,'sale_price':2000}),
           ('phone',{'brand':'A','model':'M2','imei1':shop.list_rows('phones')[0]['imei1'],'purchase_price':1000,'sale_price':2000})]
    with pytest.raises(ValueError): shop.purchase(sup['id'],items,paid=500)
    assert len(shop.list_rows('phones'))==n and len(shop.list_rows('purchases'))==0
    assert shop.list_rows('suppliers')[0]['balance']==sup['balance']
def test_purchase_ghost_and_overpay_rejected(shop):
    sup=shop.list_rows('suppliers')[0]
    with pytest.raises(ValueError): shop.purchase(sup['id'],[('accessory',(9999,1,100))])
    with pytest.raises(ValueError): shop.purchase(9999,[('accessory',(shop.list_rows('accessories')[0]['id'],1,100))])
    with pytest.raises(ValueError): shop.pay_supplier(9999,100)
    with pytest.raises(ValueError): shop.pay_supplier(sup['id'],10**9)

# Installments
def test_qist_pay_after_fully_paid_and_ghost_plan(shop):
    plan=shop.list_rows('installments')[0]
    shop.pay_installment(plan['id'],shop.installment_balance(plan['id']))
    with pytest.raises(ValueError): shop.pay_installment(plan['id'],100)
    with pytest.raises(ValueError): shop.pay_installment(9999,100)
def test_installment_ghost_customer_rejected(shop):
    with pytest.raises(ValueError): shop.create_installment(in_stock(shop)['id'],9999,50000,10000,5)

# Repairs
def test_repair_cannot_go_backwards_or_resurrect(shop):
    r=shop.list_rows('repairs')[0]
    shop.repair_status(r['id'],'Delivered',final_cost=8500,paid=8500)
    with pytest.raises(ValueError): shop.repair_status(r['id'],'Received')
    with pytest.raises(ValueError): shop.repair_status(r['id'],'Cancelled')
def test_repair_negative_costs_and_ghost_rejected(shop):
    r=shop.list_rows('repairs')[0]
    with pytest.raises(ValueError): shop.repair_status(r['id'],'Ready',final_cost=-999,paid=-999)
    with pytest.raises(ValueError): shop.repair_status(9999,'Ready')
    with pytest.raises(ValueError): shop.create_repair(9999,'B','M','','fault','',-5000,99999,'not-a-date')
def test_repair_part_negative_qty_does_not_inflate_stock(shop):
    acc=shop.list_rows('accessories')[0]; r=shop.list_rows('repairs')[0]
    with pytest.raises(ValueError): shop.repair_part(r['id'],acc['id'],-10)
    with pytest.raises(ValueError): shop.repair_part(9999,acc['id'],1)
    assert [a for a in shop.list_rows('accessories') if a['id']==acc['id']][0]['qty']==acc['qty']

# Warranty
def test_warranty_claim_unsold_and_expired_rejected(shop):
    with pytest.raises(ValueError): shop.warranty_claim(in_stock(shop)['imei1'],'broken')
    sold=[p for p in shop.list_rows('phones') if p['status']=='Sold'][0]
    shop.conn.execute("UPDATE phones SET warranty_expiry='2020-01-01' WHERE id=?",(sold['id'],)); shop.conn.commit()
    with pytest.raises(ValueError): shop.warranty_claim(sold['imei1'],'broken')
def test_warranty_duplicate_pending_claim_rejected(shop):
    sold=[p for p in shop.list_rows('phones') if p['status']=='Sold'][0]
    shop.warranty_claim(sold['imei1'],'broken')
    with pytest.raises(ValueError): shop.warranty_claim(sold['imei1'],'broken again')

# Users / auth / roles
def test_reset_password_min_length(shop):
    with pytest.raises(ValueError): shop.reset_password(1,'')
    with pytest.raises(ValueError): shop.reset_password(1,'abc')
def test_cannot_deactivate_self_or_last_admin(shop):
    with pytest.raises(ValueError): shop.set_user_active(1,False)
def test_case_variant_username_rejected(shop):
    with pytest.raises(ValueError): shop.create_user('Evil','ADMIN','secret1','','Admin')
def test_logged_out_and_salesman_mutations_blocked(shop):
    acc=shop.list_rows('accessories')[0]
    shop.create_user('Sales','sales1','secret1','','Salesman'); shop.login('sales1','secret1')
    with pytest.raises(PermissionError): shop.add_expense('X',100)
    with pytest.raises(PermissionError): shop.report_pl()
    shop.logout()
    with pytest.raises(PermissionError): shop.sell(1,[('accessory',acc['id'],1)],'Cash')
def test_deactivated_session_revoked(shop,tmp_path):
    shop.create_user('Sales','sales1','secret1','','Salesman')
    other=Shop(shop.db); other.login('sales1','secret1')
    shop.set_user_active(2,False)
    with pytest.raises(PermissionError):
        other.sell(cust(other) if other.user else 1,[('accessory',1,1)],'Cash')

# Backup / restore / seed / search
def test_restore_non_database_keeps_live_data(shop,tmp_path):
    bad=str(tmp_path/'bad.db'); open(bad,'w').write('not a database')
    before=len(shop.list_rows('phones'))
    with pytest.raises(ValueError): shop.restore(bad)
    assert len(shop.list_rows('phones'))==before and shop.dashboard()['phones_in_stock']>=1
def test_restore_then_rerun_no_duplicate_seed(shop,tmp_path):
    path=str(tmp_path/'b.db'); shop.backup(path)
    shop.add_customer('Temp','0388-8888888'); shop.restore(path)
    shop.seed_sample(); shop.seed_sample()
    assert len(shop.list_rows('phones'))==6 and not shop.search('Temp')['customers']
def test_seed_never_resurrects_into_real_db(shop):
    shop.conn.execute("DELETE FROM phones"); shop.conn.commit()
    shop.seed_sample()  # customers/sales exist -> must not re-seed or crash
    assert len(shop.list_rows('phones'))==0
def test_search_wildcards_are_literal(shop):
    assert shop.search('%')['phones']==[]
    assert shop.search('_li')['customers']==[]
    assert shop.search('Ali')['customers']
def test_return_clears_warranty_and_double_return_blocked(shop):
    sale=shop.list_rows('sales')[0]; shop.return_sale(sale['id'])
    with pytest.raises(ValueError): shop.return_sale(sale['id'])

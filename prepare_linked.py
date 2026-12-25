"""Reduce the UCI Online Retail records to one row per customer and purchase day.

The derived file is bundled, so this script is only needed to rebuild it.
Usage: python prepare_linked.py path/to/online-retail-dataset.csv
Source: Chen, D. (2015), Online Retail, UCI, doi:10.24432/C5BW33, CC BY 4.0.
"""
import hashlib,sys
import pandas as pd
SHA='a2f79bbdd4463df6db8a3f5a50b9c980ae8f645a370bf5e2c0d6097f9e817b05'
def main(path):
    assert hashlib.sha256(open(path,'rb').read()).hexdigest()==SHA,'unexpected source file'
    a=pd.read_csv(path,encoding='latin1',dtype=str)
    a=a[a.CustomerID.notna()&~a.InvoiceNo.str.startswith('C')]
    a=a[(a.Quantity.astype(float)>0)&(a.UnitPrice.astype(float)>0)]
    day=pd.to_datetime(a.InvoiceDate,format='%m/%d/%Y %H:%M').dt.normalize()
    x=pd.DataFrame(dict(customer=pd.factorize(a.CustomerID,sort=True)[0],day=(day-day.min()).dt.days))
    x=x.drop_duplicates().sort_values(['customer','day'])
    x.to_csv('inputs/online_retail_days.csv',index=False)
    print(len(x),'purchase days,',x.customer.nunique(),'customers')
if __name__=='__main__':main(sys.argv[1])

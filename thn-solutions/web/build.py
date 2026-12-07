import sys,re
logo=open('../THN-logo-moi/canh-buom-hoang-hon/THN-logo-S.svg',encoding='utf-8').read()
logo=re.sub(r'<\?xml[^>]*>','',logo).strip()
logo=re.sub(r'\swidth="[^"]*"','',logo,count=1); logo=re.sub(r'\sheight="[^"]*"','',logo,count=1)
logo=logo.replace('<svg','<svg aria-hidden="true" focusable="false"',1)
demo=sys.argv[1] if len(sys.argv)>1 else '#'
port=sys.argv[2] if len(sys.argv)>2 else '#'
for src,out in [('portfolio.src.html','portfolio.html'),('demo.src.html','demo.html')]:
    s=open(src,encoding='utf-8').read().replace('{{LOGO}}',logo).replace('{{DEMO}}',demo).replace('{{PORTFOLIO}}',port)
    open(out,'w',encoding='utf-8').write(s)
    print(out,len(s))

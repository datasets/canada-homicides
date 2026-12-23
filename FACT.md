# Fact sheet (excluded from DataHub sync)

Run in this folder; it prints every figure quoted in README.md, datapackage.json and the promotion pack.

```
python3 - <<'PY'
import csv
rd=lambda f:list(csv.DictReader(open('data/'+f+'.csv')))
H=rd('homicides');n={(int(r['year']),r['region']):int(r['homicides']) for r in H};h={(int(r['year']),r['region']):float(r['rate_per_100k']) for r in H}
C='Canada';Y=range(1961,2026);P=sorted({r['region'] for r in H if r['region_type']=='province'})
print('Canada',[(y,n[y,C],h[y,C]) for y in (1961,1974,1975,1985,1986,2002,2003,2004,2007,2013,2014,2022,2023,2024,2025)])
print('peak',max((h[y,C],y) for y in Y),'2025 / peak',round(h[2025,C]/h[1975,C],2),'last year lower than 2025',max(y for y in Y if h[y,C]<h[2025,C]),'2013 lowest since',max(y for y in range(1961,2013) if h[y,C]<=h[2013,C]))
print('biggest falls, % of rate',sorted((round((h[y,C]/h[y-1,C]-1)*100,1),y) for y in Y[1:])[:4],'count',sorted((n[y,C]-n[y-1,C],y) for y in Y[1:])[:4])
top={y:max(P,key=lambda p:h[y,p]) for y in Y};print('top province each year',[(y,top[y]) for y in range(1996,2026)],'last year not MB/SK',max(y for y in Y if top[y] not in('Manitoba','Saskatchewan')))
print('average 2021-2025',sorted(((round(sum(h[y,p] for y in range(2021,2026))/5,2),p,sum(n[y,p] for y in range(2021,2026))) for p in P+[C]),reverse=True))
print('2025 by province',sorted((h[2025,p],p) for p in P));print('Quebec 1975',h[1975,'Quebec'],'2025',h[2025,'Quebec'],'years above Canada',[y for y in Y if h[y,'Quebec']>h[y,C]])
print('changes 2024-25',sorted((n[2025,p]-n[2024,p],p) for p in P));print('Nunavut',[(y,n[y,'Nunavut'],h[y,'Nunavut']) for y in range(2022,2026)])
B=rd('by-city');c={(int(r['year']),r['city']):(int(r['homicides']),float(r['rate_per_100k'])) for r in B}
print('Toronto',[(y,*c[y,'Toronto']) for y in range(2018,2026)],'lowest rates',sorted((c[y,'Toronto'][1],y) for y in range(1981,2026))[:3],'share of fall',round((c[2024,'Toronto'][0]-c[2025,'Toronto'][0])/(n[2024,C]-n[2025,C]),2))
print('city areas',len({r['city'] for r in B}-{'Rest of Canada'}),'1983 sum',sum(v[0] for k,v in c.items() if k[0]==1983),'main',n[1983,C])
M={(int(r['year']),r['method']):int(r['homicides']) for r in rd('by-method')}
print('methods',[(y,m,M[y,m],round(100*M[y,m]/n[y,C],1)) for y in (1974,2024,2025) for m in ('Shooting','Stabbing')])
PY
```

Outside checks, 23 December 2026:
- Statistics Canada's release of 22 July 2026 (The Daily, dq260722a): "Police reported 672 homicides in 2025, 125 fewer than a year earlier. This represented 1.61 homicides per 100,000 population, down 16% from 1.93 in 2024. It was the largest year-over-year decline since 1986, resulting in the lowest rate since 2014." Same here. Its table gives -16.47% from unrounded rates; the rounded rates give -16.6%.
- Release of 22 July 2025 (dq250722a): 788 homicides in 2024, rate 1.91. The table now says 797 and 1.93.
- The build checks: provinces and territories add to Canada in all 65 years; methods add to Canada in all 52; cities add to Canada in all 45 except 1983 (682 against 684); the source's yearly change follows from its rates in every year it gives one.
- The city table's own Canada rates for 1981 to 1985 differ a little from the main table's (2.66 against 2.61 in 1981), because it uses other population figures. The main table's are the ones quoted.
- Air India: the 2018 and 2019 releases (dq181121a, dq191127a) say the long-term trend "excludes the 329 victims killed in the Air India incident that occurred in 1985". The table's own notes don't mention it, but its rates round to the charted ones (2.7 in 1985), and 704 is in line with the years either side.
- Before 1974: the same releases say the survey "began collecting information on all murders in 1961 and was expanded in 1974 to include all incidents of manslaughter and infanticide. Although details on these incidents are not available prior to 1974, counts are available from the Uniform Crime Reporting (UCR) Survey and have been included in the historical aggregate totals."
- Table notes, quoted from the metadata file. Note 2: "Homicide includes Criminal Code offences of murder, manslaughter and infanticide." Note 4: "As a result of investigations in British Columbia, there are homicides included in the totals for 2007 (5 homicides), 2004 (5 homicides), 2003 (7 homicides) and 2002 (15 homicides) that occurred in previous years." Note 5: "The total count of a given year's number of homicides could include incidents that occurred in previous years. Homicides are allotted to the year in which they become known to or are deemed homicides by police, according to the report date submitted to Statistics Canada."
- Not opened: the table web pages and the Juristat articles answered 403 to our script. The table notes come from the ZIP files instead.

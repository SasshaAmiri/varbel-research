from pathlib import Path
import csv,collections,re
D='2026-12-22'
fields='事例 主体 製品 地域 都市 分類 業態 開始 規模 状態 メニュー価格時間 注文決済 調理供給 搬送提供 在庫補充 清掃衛生 異常復旧 監視人手 能力営業時間 面積経済性'.split()
cases={}; sources={}; group=collections.defaultdict(list)
ledger=['ClaimID 関連ID SRC URL 資料発行元 公開 確認 箇所 根拠と主張 区分 独立性 確信度と限界'.split()]
def claim(k,u,t,d,l,c,a,p,h):
    assert u.startswith('https://') and re.fullmatch(r'不明|\d{4}-\d\d-\d\d',d),(u,d)
    sid=sources.setdefault(u,f'SRC-20261222-{len(sources)+1:03}')
    row=[f'C{len(ledger):03}',k,sid,u,t,d,D,l,c,a,p or '当事者公表',h or '中・独立確認なし']
    ledger.append(row);group[k].append(row)
for f in sorted(Path('data').glob('*-01.tsv')):
 for r in csv.reader(f.open(),delimiter='\t',quoting=csv.QUOTE_NONE):
    assert len(r)==28,r
    k='CASE-%03d'%int(r[0]);r[0]=k
    cases.setdefault(k,r[:20])
    if k=='CASE-022' and 'sec.gov' in r[20]:
        r[24]='2025年度末30店舗が使用と報告。'+r[24]
        cases[k][8]='2025年度末30店（部分導入）'
    claim(k,*r[20:])
claim('CASE-041','https://www.mcd-holdings.co.jp/content/pdf/mcdh260226_1.pdf','日本マクドナルドHD／第55期事業報告','不明','pp.26,29 設備投資・主要事業','直営・FC併用。新店・改装・リビルド中心の投資。自律化単独額不明','企業による主張','会社報告','高・投資阻害の証拠なし')
claim('制度','https://www.mhlw.go.jp/content/001580676.pdf','厚労省・消費者庁／健生食監発0930第5号・消食基第591号','2025-09-30','前文・1(1)〜(4)','常駐なしの全自動調理機による飲食店営業は一般衛生管理とHACCPに沿う管理。少なくとも毎日施設点検、温度センサー等確認、配管洗浄殺菌、洗浄済み部品の衛生的運搬交換。通知当時営業実態も少ないと明記','事実','行政一次','高・個別機種の区分は別途確認')
claim('制度','https://www.mhlw.go.jp/web/t_doc?dataId=78332000&dataType=0&pageNo=5','厚労省／食品衛生法施行規則','不明','別表第20 一(5)(6)・二','時間超過品の提供防止、異常時連絡先掲示。調理機能付き自販機は屋内・洗浄等の条件を含む別区分あり','事実','法令','高・自治体基準要照合')
claim('制度','https://www.mhlw.go.jp/content/001643460.pdf#page=33','厚労省／営業ごとの基準','不明','別表第20 一(2)','異常時に営業者が停止できる機能','事実','行政資料・同規則','高・自動復旧の義務を意味しない')
def write(f,rows):
 with open('data/'+f,'w') as out:csv.writer(out,lineterminator='\n').writerows(rows)
write('claims-01.csv',ledger)
def citation(r):
 i,k,s,u,t,d,v,l,c,a,p,h=r
 return f'- {i} {k} {s} [{t}]({u}) 公開 {d}／確認 {v}。{l}【{a}】{c}。{p}。{h}'
for u,s in sources.items():
 Path('sources/'+s+'.md').write_text('# '+s+'\n\n'+'\n'.join(citation(r) for r in ledger if r[3]==u)+'\n')
db=[fields+['出典','Claim']]
for k,b in sorted(cases.items()):
 if k=='CASE-021':b[5]='I候補'
 rows=group[k]
 db.append(b+[';'.join(dict.fromkeys(r[j] for r in rows)) for j in (2,0)])
 Path('cases/'+k+'-01.md').write_text('# '+k+' '+b[2]+'\n\n項目 | 探索記録（区分・確度は下記各根拠を参照）\n---|---\n'+'\n'.join(a+' | '+v for a,v in zip(fields,b))+'\n\n## 根拠と反証\n\n'+'\n'.join(map(citation,rows))+'\n\n【不明点】各欄で明示されない仕入・加工・輸送・保存、巡回頻度、停電・通信断・故障別復旧、面積、投資・人件・物流・保守洗浄光熱費、販売量、損益・回収、現時点の稼働は不明。工程記載から省人効果は推定しない。\n')
write('cases-01.csv',db)
print(len(cases),len(sources),len(ledger)-1,collections.Counter(b[5] for b in cases.values()),ledger[-3][0:3])
hyp=[
('技術未成熟','022 投入に人手、079 鍋洗浄後も設備清掃','068 特定メニューで一連の無常駐を主張','技術｜同一食材千食で無介入完了率と詰まり工程を特定。対照と同水準なら工程別に弱める'),
('設備保守費が節約額超','024 償却負担増、087 黒字化未達。個別の因果不明','068 現地工数が小さい可能性。E02では逆転可能','財務｜相見積3件と実働ログで5年費用差を確定'),
('既存網・FCが阻害','040 改装とFC調整が必要になり得る、072 調達依存','047 全店QR展開、045 配膳機の多台数展開','事業｜直営・FC各3店で承認期間と改装見積を比較。差がなければ弱める'),
('衛生・安全・復旧が障壁','095 日次点検、006 販売停止、041 清掃休止','005 再開、095 運用の道筋がある','品質｜保健所に工程を照会し洗浄・停止・再開試験全件合格と費用を確認'),
('多品種・接客に限界','050 品目除外、009 客単価への懸念','037 多品種訴求、071 具材の個別分配','商品｜同価格で2品対6品の粗利と洗浄時間を曜日別に比較'),
('少人数で十分効率的','007 有人厨房とセルフ受取、060 盛付を人に残す','021 残る人員の確保難、068 常駐削減余地','運営｜同区画交差試験で外部込み人時と利益を比較。E02の逆転線で判断'),
('需要・顧客価値が不足','024 台数増と減収、077 都市店閉鎖。需要原因は未確定','068 再来客販売、053 購入観察。持続性不明','営業｜有料販売8週で再購入と欠品補正前後の需要を測り損益分岐と照合'),
('部分化後の追加利益が小さい','045 運搬機械化、048 工場小分けで削減余地縮小の可能性','068 常駐時間をまとめて外せる可能性、E01で差益あり','財務｜部分化済み対照の最後のシフト削減額と追加設備年額を比較')]
def refs(s):
 return re.sub(r'(?<![A-Z])\b(\d{3})\b',lambda m:'C'+m[1]+'('+ledger[int(m[1])][2]+'・'+ledger[int(m[1])][9]+')',s)
Path('hypotheses/HYP-001-008.md').write_text('# 競合仮説｜全て仮説、検証状況は保留。直接の不採用理由は未確認\n\n[原典と根拠](../data/claims-01.csv)・[推計](../reports/M01.md)。反証欄は対立する観測や可能性を含む。\n\nID・仮説|支持方向|反証方向|次の担当・完了基準\n---|---|---|---\n'+'\n'.join(f'HYP-{i:03} {a}|{refs(b)}|{refs(c)}|{d}' for i,(a,b,c,d) in enumerate(hyp,1))+'\n')
# 01で原典と範囲を照合した行のみ。新規IDのある共有表は上書きしない。
approved={21:(68,'営業中無常駐との自社回顧、仕込み・補充・清掃は有人','002;007'),22:(72,'部分導入、供給依存の開示','003;008'),43:(45,'配膳機の台数、店舗数は別','006;008'),44:(47,'国内QR注文と工場小分け','003;008'),48:(52,'発表地点と上野での利用記録を区別','001;007'),53:(60,'鍋洗浄まで機械化、盛付位置に人','001;006')}
old=list(csv.reader(open('data/competitor-comparison.csv')))
table=[old[0]]
for num,(primary,summary,hyps) in approved.items():
 k=f'CASE-{num:03}'
 r=ledger[primary];b=cases[k];assert r[1]==k
 u='不明';z='不明点';cl='企業による主張'
 table.append([k,b[1],b[2],b[5],u,b[3],b[6],'独自商品希望税込790円' if num==48 else u,cl if num==48 else z,';'.join(s for s in b[11:14] if s!=u),u,z,u,b[8],z if b[8]==u else cl,u,b[9] if num==21 else '総工数不明','拠点損益;停止時対応',';'.join(x[2] for x in group[k]),r[3],r[5],D,summary,';'.join('HYP-'+x for x in hyps.split(';')),'ASTRA','approved',D])
assert all(len(x)==27 for x in table)
assert len(old)==1 or old==table
write('competitor-comparison.csv',table)

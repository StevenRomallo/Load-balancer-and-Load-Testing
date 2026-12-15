from pathlib import Path
import csv, statistics, json
from xml.sax.saxutils import escape
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, KeepTogether, Image
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import A4
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
root=Path(__file__).resolve().parent.parent
rows=list(csv.DictReader((root/'results/demo_alternative/summary.csv').open(encoding='utf-8')))
if len(rows)!=6: raise ValueError('Six actual demo runs required')
pdfmetrics.registerFont(TTFont('ArialDraft',r'C:\Windows\Fonts\arial.ttf'))
pdfmetrics.registerFont(TTFont('ArialDraftBold',r'C:\Windows\Fonts\arialbd.ttf'))
pdfmetrics.registerFontFamily('ArialDraft',normal='ArialDraft',bold='ArialDraftBold')
doc=Document(); sec=doc.sections[0]; sec.page_width=Cm(21); sec.page_height=Cm(29.7)
for side in ('top_margin','bottom_margin','left_margin','right_margin'): setattr(sec,side,Cm(2.54))
normal=doc.styles['Normal']; normal.font.name='Arial'; normal.font.size=Pt(11); normal.paragraph_format.line_spacing=1.15
for sty,size in (('Title',16),('Heading 1',13)):
 style=doc.styles[sty]; style.font.name='Arial'; style.font.size=Pt(size); style.font.bold=True; style.font.color.rgb=RGBColor(0,0,0)
 fonts=style.element.get_or_add_rPr().rFonts
 if fonts is not None:
  for attr in ('asciiTheme','hAnsiTheme','eastAsiaTheme','cstheme'):
   fonts.attrib.pop(qn('w:'+attr),None)
for border in doc.styles['Title'].element.xpath('./w:pPr/w:pBdr/w:bottom'): border.set(qn('w:val'),'nil')
footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER
field=OxmlElement('w:fldSimple'); field.set(qn('w:instr'),'PAGE'); footer._p.append(field)
styles=getSampleStyleSheet(); styles.add(ParagraphStyle(name='ReportBody',fontName='ArialDraft',fontSize=10.5,leading=13.5,spaceAfter=6)); styles.add(ParagraphStyle(name='ReportHeading',fontName='ArialDraftBold',fontSize=13,leading=16,spaceBefore=9,spaceAfter=5,keepWithNext=True)); styles.add(ParagraphStyle(name='ReportCover',fontName='ArialDraftBold',fontSize=17,leading=23,alignment=TA_CENTER)); styles.add(ParagraphStyle(name='ReportCenter',fontName='ArialDraft',fontSize=11,leading=16,alignment=TA_CENTER))
story=[]
def para(text): doc.add_paragraph(text); story.append(Paragraph(escape(text),styles['ReportBody']))
def heading(text): doc.add_heading(text,1); story.append(Paragraph(escape(text),styles['ReportHeading']))
def table(headers, data):
 t=doc.add_table(rows=1,cols=len(headers)); t.style='Table Grid'
 for c,v in zip(t.rows[0].cells,headers):
  c.text=str(v); shade=OxmlElement('w:shd'); shade.set(qn('w:fill'),'E5E5E5'); c._tc.get_or_add_tcPr().append(shade)
 for row in data:
  cells=t.add_row().cells
  for c,v in zip(cells,row): c.text=str(v)
 for row in t.rows:
  for cell in row.cells:
   for para_ in cell.paragraphs:
    for run in para_.runs: run.font.name='Arial'; run.font.size=Pt(9)
 pdf=Table([headers]+data,repeatRows=1,hAlign='LEFT'); pdf.setStyle(TableStyle([('FONTNAME',(0,0),(-1,0),'ArialDraftBold'),('FONTNAME',(0,1),(-1,-1),'ArialDraft'),('FONTSIZE',(0,0),(-1,-1),9),('BACKGROUND',(0,0),(-1,0),colors.lightgrey),('GRID',(0,0),(-1,-1),0.4,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('ALIGN',(1,1),(-1,-1),'RIGHT')])); story.append(pdf); story.append(Spacer(1,8))
cover='NGINX LOAD BALANCING, DOCKER HORIZONTAL SCALING, AND GRAFANA k6'
doc.add_paragraph('DRAFT — BELUM UNTUK DIKUMPULKAN',style='Title').alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph(cover,style='Title').alignment=WD_ALIGN_PARAGRAPH.CENTER
for x in ['Steven Romallo','101012330128','Telkom University','Cloud Computing & Containerization','2026']:
 doc.add_paragraph(x).alignment=WD_ALIGN_PARAGRAPH.CENTER
story.extend([Spacer(1,130),Paragraph('DRAFT — BELUM UNTUK DIKUMPULKAN',styles['ReportCover']),Spacer(1,25),Paragraph(escape(cover),styles['ReportCover']),Spacer(1,35)]+[Paragraph(escape(x),styles['ReportCenter']) for x in ['Steven Romallo','101012330128','Telkom University','Cloud Computing & Containerization','2026']])
doc.add_page_break(); story.append(PageBreak())
para('Draft ini menyajikan implementasi dan demo lokal. Dua PDF referensi dan Lab ID dosen belum tersedia; benchmark individual serta challenge final belum dilakukan.')
heading('1. Konfigurasi praktikum')
table(['Parameter','Konfigurasi'],[['X / Y / Z','128 / 28 / 8'],['Port / iterasi','8128 / 162800'],['Replica awal / skala','2 / 6'],['VU puncak','58'],['Lab ID','Menunggu dosen'],['Host','Intel Core i7-12700H, 14 core / 20 logical, RAM 16,78 GB'],['Docker','Desktop 4.91.0; Engine 29.8.0; alokasi 20 CPU dan sekitar 7,57 GiB'],['k6','2.4.0 portable']])
heading('2. Implementasi sistem')
para('Klien localhost → NGINX → Flask/Gunicorn pada jaringan Docker bridge. NGINX dipublikasikan ke 127.0.0.1:8128; backend menggunakan port internal 5000 dan satu worker. API menyediakan /, /health, dan /work. Routing aktual pada satu, dua, dan enam replica telah diuji dengan Lab ID sementara. Implementasi workload masih perlu dicocokkan dengan modul.')
heading('3. Skenario pengujian')
para('Rencana individual: A = 1 replica, B = 2 replica, C = 6 replica; masing-masing tiga run, 70 detik, hingga 58 VU, 162800 iterasi. Threshold: P95 < 300 ms, failed requests < 1%, checks = 100%. Data final belum tersedia.')
heading('4. Hasil demo alternatif — bukan benchmark individual')
para('Demo aktual menggunakan port 18129 karena port 8080 dipakai Jenkins. Konfigurasi: 150000 iterasi, hingga 50 VU, 70 detik dan tiga run per skenario; Lab ID DEMO_PLACEHOLDER. Hasil ini tidak menggantikan benchmark individual. Host menjalankan container lain sehingga hasil mencerminkan kondisi tersebut.')
results=[]
for r in rows: results.append([r['run'],r['replicas'],f"{float(r['requests_per_s']):.2f}",f"{float(r['avg_ms']):.2f}",f"{float(r['p95_ms']):.2f}",f"{float(r['failed_percent']):.2f}"])
table(['Run','Replica','Req/s','Rata-rata ms','P95 ms','Gagal %'],results)
med=[]
for group,n in [('A',1),('B',4)]:
 v=[r for r in rows if r['run'].startswith(group)]
 med.append([str(n),f"{statistics.median(float(r['requests_per_s']) for r in v):.2f}",f"{statistics.median(float(r['avg_ms']) for r in v):.2f}",f"{statistics.median(float(r['p95_ms']) for r in v):.2f}",f"{statistics.median(float(r['failed_percent']) for r in v):.2f}"])
table(['Replica','Req/s median','Rata-rata ms','P95 ms','Gagal %'],med)
img=root/'graphs/demo_alternatif.png'
if img.exists():
 doc.add_picture(str(img),width=Cm(15)); doc.add_paragraph('Gambar 1. Median demo pada port alternatif.')
 story.append(Image(str(img),width=420,height=179)); story.append(Paragraph('Gambar 1. Median demo pada port alternatif.',styles['ReportBody']))
para('Seluruh checks demo lulus dan failed requests 0%. P95 kurang dari 300 ms hanya pada A3; lima run lainnya melewati threshold. Empat replica memiliki throughput median lebih tinggi pada demo ini, tetapi P95 median juga lebih tinggi. Data ini tidak cukup untuk memastikan penyebabnya; monitoring resource per run demo tidak tersedia.')
heading('5. Analisis performa individual')
para('Perhitungan speedup, efisiensi scaling, perubahan P95 dan analisis bottleneck menunggu sembilan run individual dan monitoring resource aktual.')
heading('6. Individual challenge — steady vs spike')
para('Rancangan tambahan: enam replica, durasi 70 detik, puncak 58 VU, tiga run per profil. Validasi skrip dilakukan sekali per profil menggunakan port 18131 dan Lab ID VALIDATION_ONLY; ini bukan challenge final.')
challenge=[]
for profile in ('steady','spike'):
 metrics=json.loads((root/'results/validation/challenge_load'/f'{profile}.json').read_text(encoding='utf-8-sig'))['metrics']
 challenge.append([profile.title(),f"{metrics['http_reqs']['rate']:.2f}",f"{metrics['http_req_duration']['avg']:.2f}",f"{metrics['http_req_duration']['p(95)']:.2f}",f"{100*metrics['http_req_failed']['value']:.2f}"])
table(['Validasi','Req/s','Rata-rata ms','P95 ms','Gagal %'],challenge)
para('Kedua run mencapai 58 VU dan semua checks lulus; P95 steady melewati 300 ms. Satu run per profil tidak cukup untuk menarik kesimpulan tentang perbedaan trafik; hasil final menunggu Lab ID dosen dan tiga pengulangan.')
resource=list(csv.DictReader((root/'results/validation/challenge_resource_analysis/resource_summary.csv').open(encoding='utf-8')))
table(['Profil','Sampel','CPU rata2 %','CPU puncak %','Memori rata2 MiB','Memori puncak MiB'],[[r['run'].title(),r['complete_samples'],f"{float(r['mean_cpu_pct_sum']):.2f}",f"{float(r['peak_cpu_pct_sum']):.2f}",f"{float(r['mean_memory_mib_sum']):.2f}",f"{float(r['peak_memory_mib_sum']):.2f}"] for r in resource])
para('Resource adalah jumlah enam backend dan satu NGINX pada 10 sampel lengkap per run. CPU Docker 100% setara satu CPU logis sehingga total dapat melampaui 100%. Sampel mencakup periode di sekitar awal dan akhir run; tidak mencakup k6 atau container lain dan tidak tepat disejajarkan dengan tahap trafik. Perbedaan ini belum membuktikan penyebab perubahan latency.')
para('Pada sampel yang tersedia, CPU rata-rata spike sekitar 5,16% lebih rendah dan memori rata-ratanya sekitar 3,98% lebih tinggi daripada steady. Perbandingan deskriptif ini berasal dari satu run per profil; jeda sampling termasuk waktu docker stats dan bukan interval tepat lima detik.')
resource_img=root/'graphs/challenge_validation_resources.png'
if resource_img.exists():
 doc.add_picture(str(resource_img),width=Cm(15)); doc.add_paragraph('Gambar 2. Sampel resource validasi challenge.')
 story.append(Image(str(resource_img),width=420,height=184)); story.append(Paragraph('Gambar 2. Sampel resource validasi challenge.',styles['ReportBody']))
heading('7. Pembahasan')
para('Scaling tidak selalu memperbaiki P95; demo menunjukkan hasil demikian, tetapi penyebabnya belum teridentifikasi. Beberapa container pada satu host tetap berbagi titik kegagalan host. Manual scaling dilakukan oleh operator, sedangkan autoscaling mengubah kapasitas berdasarkan aturan atau metrik.')
heading('8. Kesimpulan sementara')
para('Deployment lokal dan routing telah diverifikasi. Demo menunjukkan kenaikan throughput pada empat replica dan P95 median yang lebih tinggi. Kesimpulan untuk konfigurasi individual menunggu hasil eksperimen final.')
report=root/'report'; doc.save(report/'Laporan_DRAFT_101012330128.docx')
def page(canvas,document):
 canvas.setFont('ArialDraft',9); canvas.drawCentredString(A4[0]/2,36,str(document.page))
SimpleDocTemplate(str(report/'Laporan_DRAFT_101012330128.pdf'),pagesize=A4,leftMargin=72,rightMargin=72,topMargin=72,bottomMargin=72).build(story,onFirstPage=page,onLaterPages=page)
print('Generated draft from six actual demo summaries.')

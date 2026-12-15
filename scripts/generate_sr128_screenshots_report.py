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
from reportlab.lib.utils import ImageReader
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
root=Path(__file__).resolve().parent.parent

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
 for index,row in enumerate(t.rows):
  trpr=row._tr.get_or_add_trPr(); trpr.append(OxmlElement('w:cantSplit'))
  if index == 0: trpr.append(OxmlElement('w:tblHeader'))
  for cell in row.cells:
   for para_ in cell.paragraphs:
    para_.paragraph_format.keep_with_next = index < len(t.rows)-1
    for run in para_.runs: run.font.name='Arial'; run.font.size=Pt(9)
 pdf=Table([headers]+data,repeatRows=1,hAlign='LEFT'); pdf.setStyle(TableStyle([('FONTNAME',(0,0),(-1,0),'ArialDraftBold'),('FONTNAME',(0,1),(-1,-1),'ArialDraft'),('FONTSIZE',(0,0),(-1,-1),9),('BACKGROUND',(0,0),(-1,0),colors.lightgrey),('GRID',(0,0),(-1,-1),0.4,colors.grey),('VALIGN',(0,0),(-1,-1),'TOP'),('ALIGN',(1,1),(-1,-1),'RIGHT')])); story.append(pdf); story.append(Spacer(1,8))

def screenshot(name,caption):
 path=root/'screenshots/user_submission'/name
 if not path.exists(): raise FileNotFoundError(path)
 w,h=ImageReader(str(path)).getSize()
 doc.add_picture(str(path),width=Cm(15.5)); doc.paragraphs[-1].paragraph_format.keep_with_next=True
 cap=doc.add_paragraph(caption); cap.paragraph_format.space_after=Pt(8)
 for run in cap.runs: run.italic=True; run.font.size=Pt(9)
 style=ParagraphStyle(name='Cap'+name,fontName='ArialDraft',fontSize=9,leading=11,spaceAfter=8)
 story.append(KeepTogether([Image(str(path),width=440,height=440*h/w),Paragraph(escape(caption),style)]))

def load(name):
 with (root/'results/processed'/name).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))
allruns=load('benchmark_all_runs.csv'); medians=load('benchmark_median.csv'); comps=load('performance_comparison.csv'); challengem=load('challenge_median.csv'); resources=load('resource_medians.csv')
if (len(allruns),len(medians),len(challengem)) != (9,3,2): raise ValueError('Incomplete k6 experiments: report cannot be generated')
def num(x):return f'{float(x):.2f}'
cover='NGINX LOAD BALANCING, DOCKER HORIZONTAL SCALING, AND GRAFANA k6'
doc.add_paragraph('DRAFT — VERIFIKASI ATURAN PENDING',style='Title').alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph(cover,style='Title').alignment=WD_ALIGN_PARAGRAPH.CENTER
for x in ['Steven Romallo','101012330128','Telkom University','Cloud Computing & Containerization','2026']: doc.add_paragraph(x).alignment=WD_ALIGN_PARAGRAPH.CENTER
story.extend([Spacer(1,130),Paragraph('DRAFT — VERIFIKASI ATURAN PENDING',styles['ReportCover']),Spacer(1,25),Paragraph(escape(cover),styles['ReportCover']),Spacer(1,35)]+[Paragraph(escape(x),styles['ReportCenter']) for x in ['Steven Romallo','101012330128','Telkom University','Cloud Computing & Containerization','2026']]);doc.add_page_break();story.append(PageBreak())
para('Eksperimen aktual menggunakan Lab ID SR-128 yang dipilih sendiri atas instruksi mahasiswa. Kesesuaian ID dan implementasi dengan ketentuan dosen belum diverifikasi karena PDF referensi belum tersedia. Container lain tetap berjalan pada host selama pengujian.')
heading('1. Konfigurasi praktikum')
table(['Parameter','Konfigurasi'],[['X / Y / Z','128 / 28 / 8'],['Lab ID','SR-128 (dipilih sendiri)'],['Host port / iterasi','127.0.0.1:8128 / 162800'],['Replica awal / skala','2 / 6'],['Peak VU','58'],['Host','Intel Core i7-12700H, 14 core / 20 logical, RAM 16,78 GB'],['Docker','Desktop 4.91.0; Engine 29.8.0; 20 CPU, sekitar 7,57 GiB'],['Tool','Python Flask + Gunicorn; NGINX; Grafana k6 2.4.0']])
heading('2. Implementasi sistem')
para('Klien localhost menuju NGINX pada port 8128 lalu Flask/Gunicorn di jaringan bridge. Hanya gateway membuka port host. Backend menyediakan /, /health dan /work; Gunicorn menggunakan satu worker dan satu thread. Jumlah replica dan ID unik diperiksa sebelum run, dan NGINX direstart setelah perubahan replica. Log routing sebelum run serta contoh respons API yang diambil setelah benchmark tersedia di folder results/logs.')
para('Pada demonstrasi, pemeriksaan dua replica sempat menghasilkan pesan bahwa enam replica terdeteksi. Penyebabnya adalah jumlah replica aktif masih enam; pengguna kemudian menurunkan jumlah replica menjadi dua, me-restart NGINX, dan mengulangi verifikasi sebelum scaling ke enam kembali. Tangkapan berikut disertakan apa adanya.')
screenshot('02_deployment_api.png','Bukti 1. Deployment, konfigurasi, dan respons API; pesan merah menunjukkan ketidaksesuaian jumlah replica pada pemeriksaan awal.')
screenshot('05_deployment_api.png','Bukti 2. Tampilan lain dari deployment dan respons API yang sama; kesalahan awal masih terlihat.')
screenshot('03_scaling.png','Bukti 3. Penyesuaian ke dua replica, verifikasi dua ID, dan scaling kembali ke enam; enam ID lengkap tampak pada bukti berikutnya.')
heading('3. Skenario pengujian')
para('Skenario A, B, dan C menggunakan masing-masing 1, 2, dan 6 replica, tiga kali per skenario. Profil k6 terdiri atas 10 detik menuju 20 VU, 20 detik menuju 58 VU, 30 detik pada 58 VU, lalu 10 detik menuju nol. Workload 162800 iterasi. Threshold P95 < 300 ms, failed requests < 1%, dan checks = 100%. Threshold gagal tetap disimpan.')
heading('4. Hasil benchmark individual')
table(['Run','Req/s','Rata-rata ms','P95 ms','Gagal %','Checks %'],[[r['run'],num(r['throughput']),num(r['avg_ms']),num(r['p95_ms']),num(r['failed_pct']),num(float(r['checks_rate'])*100)] for r in allruns])
para('Tabel 1. Hasil aktual tiap run; seluruh hasil menggunakan SR-128. Threshold P95 dievaluasi pada masing-masing run, bukan hanya median.')
screenshot('01_k6_A1.png','Bukti 4. Ringkasan log k6 A1 yang dibuka kembali; P95 375,23 ms melewati threshold, sementara checks lulus dan failed requests 0%.')
screenshot('04_benchmark.png','Bukti 5. Enam ID replica dan tabel sembilan run beserta median, ditampilkan dari berkas hasil.')
screenshot('06_benchmark.png','Bukti 6. Tampilan lain dari enam ID dan tabel hasil benchmark yang sama.')
table(['Replica','Req/s','Rata-rata ms','P95 ms','Gagal %'],[[str(n),num(r['throughput']),num(r['avg_ms']),num(r['p95_ms']),num(r['failed_pct'])] for n,r in zip((1,2,6),medians)])
para('Tabel 2. Median per metrik dari tiga run pada setiap skenario.')
for filename,caption in [('throughput.png','Gambar 1. Median throughput.'),('p95_ms.png','Gambar 2. Median P95 latency.')]:
 img=root/'graphs'/filename
 if img.exists():
  doc.add_picture(str(img),width=Cm(13));doc.add_paragraph(caption);story.append(Image(str(img),width=350,height=263));story.append(Paragraph(escape(caption),styles['ReportBody']))
failed95=[r['run'] for r in allruns if float(r['p95_ms'])>=300]
para('Run dengan P95 tidak memenuhi ambang: '+(', '.join(failed95) if failed95 else 'tidak ada')+'. HTTP failed requests dan checks dicantumkan terpisah karena keduanya mengukur hal yang berbeda.')
fastest=max(zip((1,2,6),medians),key=lambda x:float(x[1]['throughput']))
low95=min(zip((1,2,6),medians),key=lambda x:float(x[1]['p95_ms']))
para('Median throughput tertinggi terjadi pada '+str(fastest[0])+' replica ('+num(fastest[1]['throughput'])+' req/s); median P95 terendah pada '+str(low95[0])+' replica ('+num(low95[1]['p95_ms'])+' ms). Perbedaan tidak membuktikan penyebab karena beban host bersama tidak dikendalikan.')
heading('5. Perhitungan dan resource')
para('Peningkatan throughput = (Tn − T1) / T1 × 100%; penurunan P95 = (P951 − P95n) / P951 × 100%; speedup = Tn / T1; efisiensi = speedup / jumlah replica × 100%. Semua nilai memakai median per metrik; nilai negatif berarti berlawanan arah dengan nama metrik.')
table(['Replica','Throughput Δ %','P95 turun %','Speedup','Efisiensi %'],[[r['replicas'],num(r['throughput_improvement_pct']),num(r['p95_reduction_pct']),num(r['speedup']),num(r['scaling_efficiency_pct'])] for r in comps])
para('Contoh substitusi untuk enam replica: speedup = '+num(medians[2]['throughput'])+' / '+num(medians[0]['throughput'])+' = '+num(comps[2]['speedup'])+'; efisiensi = '+num(comps[2]['speedup'])+' / 6 × 100% = '+num(comps[2]['scaling_efficiency_pct'])+'%.')
table(['Skenario','CPU rata2 %','CPU puncak %','Mem rata2 MiB','Mem puncak MiB'],[[r['scenario'],num(r['mean_cpu_pct_sum']),num(r['peak_cpu_pct_sum']),num(r['mean_memory_mib_sum']),num(r['peak_memory_mib_sum'])] for r in resources])
para('Tabel 3. Median tiga run dari jumlah backend sesuai skenario dan satu gateway. Median resource spike tidak dihitung karena spike_3 memiliki satu sampel yang tidak lengkap; spike_2 hanya memiliki tujuh sampel. CPU adalah jumlah persentase container (100% kira-kira satu CPU logis), sehingga dapat melebihi 100%. Monitoring tidak mencakup k6 atau container lain. Sampling tidak diselaraskan tepat dengan tahapan VU; data tidak menetapkan penyebab bottleneck secara pasti.')
heading('6. Challenge individual — steady dan spike')
para('Kedua profil memakai enam replica, 162800 iterasi, puncak 58 VU, 70 detik dan tiga run. Steady naik secara bertahap; spike naik cepat dari 20 ke 58 VU lalu turun. Profil dan jumlah pengulangan adalah rancangan tambahan yang masih perlu dicocokkan dengan materi dosen.')
table(['Profil','Req/s','Rata-rata ms','P95 ms','Gagal %'],[[r['scenario'],num(r['throughput']),num(r['avg_ms']),num(r['p95_ms']),num(r['failed_pct'])] for r in challengem])
img=root/'graphs/challenge.png'
if img.exists(): doc.add_picture(str(img),width=Cm(15)); doc.add_paragraph('Gambar 3. Median challenge.');story.append(Image(str(img),width=420,height=184));story.append(Paragraph('Gambar 3. Median challenge.',styles['ReportBody']))
cs,cp=challengem
higher='steady' if float(cs['p95_ms'])>float(cp['p95_ms']) else 'spike' if float(cp['p95_ms'])>float(cs['p95_ms']) else 'sama pada keduanya'
para('Median P95 lebih tinggi pada '+higher+'. Median throughput steady '+num(cs['throughput'])+' req/s dan spike '+num(cp['throughput'])+' req/s; median failed requests masing-masing '+num(cs['failed_pct'])+'% dan '+num(cp['failed_pct'])+'%. Median CPU dan memori steady tersedia pada Tabel 3; median spike belum tersedia karena satu sampel tidak lengkap. Profil VU berbeda, host berbagi resource dengan container lain, dan hasil bersifat khusus untuk konfigurasi pengujian ini.')
heading('7. Pembahasan')
para('Scaling tidak selalu memperbaiki P95; bandingkan nilai pada Tabel 2. Beberapa container pada satu host masih berbagi titik kegagalan host dan belum memberikan ketersediaan lintas host. Manual scaling memerlukan tindakan operator; autoscaling mengubah kapasitas berdasarkan aturan atau metrik. Identifikasi bottleneck membutuhkan pengukuran tambahan pada host dan generator beban.')
heading('8. Kesimpulan sementara')
para('Sistem lokal berhasil melayani pengujian dengan routing ke replica. Hasil aktual dan median tercantum pada tabel; interpretasi akhir serta kesiapan pengumpulan menunggu pemeriksaan PDF dosen dan konfirmasi penggunaan Lab ID yang dipilih sendiri.')
report=root/'report';doc.save(report/'Laporan_SR128_dengan_Screenshot_DRAFT.docx')
def page(canvas,document): canvas.setFont('ArialDraft',9);canvas.drawCentredString(A4[0]/2,36,str(document.page))
SimpleDocTemplate(str(report/'Laporan_SR128_dengan_Screenshot_DRAFT.pdf'),pagesize=A4,leftMargin=72,rightMargin=72,topMargin=72,bottomMargin=72).build(story,onFirstPage=page,onLaterPages=page)
print('Generated report draft from actual SR-128 results.')

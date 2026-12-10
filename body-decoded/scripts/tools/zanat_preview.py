import sys, os, importlib.util
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,ROOT)
import zart as Z
from reportlab.pdfgen import canvas
spec=importlib.util.spec_from_file_location("bc",os.path.join(ROOT,"build_carousel.py")); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def panel(path, theme, specs, W=1500, H=900):
    br=m.load_brand({"brand":{"theme":theme}})
    pdf=path.rsplit('.',1)[0]+'.pdf'
    c=canvas.Canvas(pdf,pagesize=(W,H)); c.setFillColor(m.HexColor(br["bg"])); c.rect(0,0,W,H,stroke=0,fill=1)
    n=len(specs); pw=(W-40)/n
    for i,sp in enumerate(specs):
        sc=Z.scene(sp['region'],sp['view'],show=sp.get('show',()),hi=sp.get('hi',()),ghost=sp.get('ghost',()),hide=sp.get('hide',()),side=sp.get('side','r'),muscles=sp.get('muscles','ghost'))
        Z.draw(c,br,sc,20+i*pw,H-20,pw-10,H-40)
    c.save()
    import pypdfium2 as pdfium
    pdfium.PdfDocument(pdf)[0].render(scale=1).to_pil().save(path)
NEW = {  # review sheets for Part 3: region -> (theme, [(view, hi, show)])
    'elbow': ('volt', [('front', ['ulnar_collateral_ligament', 'radial_collateral_ligament'], ['annular_ligament_of_radius']), ('lateral', ['biceps'], []), ('back', ['triceps'], [])]),
    'wrist_hand': ('ice', [('front', ['scaphoid', 'lunate'], ['carpal_bones']), ('back', ['metacarpals'], []), ('lateral', ['thumb'], [])]),
    'foot': ('volt', [('lateral', ['plantar_fascia'], ['tarsal_bones']), ('front', ['metatarsals'], []), ('back', ['achilles'], [])]),
    'chest': ('ice', [('front', ['rib_cage'], []), ('back', ['ribs'], []), ('lateral', ['sternum'], ['costal_cartilages'])]),
    'skull': ('volt', [('front', ['facial_bones'], []), ('lateral', ['mandible'], ['temporomandibular_joint']), ('back', ['cranial_bones'], [])]),
}


def review(outdir):
    for rg, (theme, vs) in NEW.items():
        panel(os.path.join(outdir, f'part3-{rg}.png'), theme, [dict(region=rg, view=v, hi=h, show=sh) for v, h, sh in vs])


if __name__=="__main__":
    if len(sys.argv) > 1 and sys.argv[1] == 'review':
        review(sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, '..', 'references', 'review')); sys.exit()
    panel('prev_shoulder.png','volt',[
      dict(region='shoulder',view='back',hi=['rotator_cuff']),
      dict(region='shoulder',view='front',hi=['supraspinatus'],show=['rotator_cuff','glenohumeral_ligaments','acromioclavicular_ligaments','coraco_acromial_ligament','glenoid_labrum']),
      dict(region='shoulder',view='lateral',hi=['rotator_cuff'])])
    panel('prev_knee.png','ice',[
      dict(region='knee',view='front',hi=['quadriceps'],show=['knee_ligaments','menisci','patellar_retinacula']),
      dict(region='knee',view='back',hi=['acl','pcl'],show=['menisci','mcl','lcl']),
      dict(region='knee',view='lateral',hi=['menisci'],show=['knee_ligaments'])])

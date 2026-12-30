# Run with QGIS 4.4 Python runtime; only ODbL OpenStreetMap-derived input, no BIG geometries.
from pathlib import Path
import csv,json,hashlib,collections,os
from qgis.core import *
B=Path(__file__).resolve().parents[1]
SRC=B/'data/source38-boundaries-odbl.geojson'
CROSS=B/'data/display-geography-crosswalk.csv'
out=B/'data/legacy34-boundaries-odbl.geojson'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
app=QgsApplication([],False)
if os.environ.get('QGIS_PREFIX_PATH'): app.setPrefixPath(os.environ['QGIS_PREFIX_PATH'],True)
app.initQgis()
layer=QgsVectorLayer(str(SRC),'OpenStreetMap-derived 38 current provinces','ogr')
assert layer.isValid() and layer.featureCount()==38 and layer.crs().authid()=='EPSG:4326'
mapping={r['current_bps_code']:r for r in csv.DictReader(CROSS.open())}; assert len(mapping)==38
groups=collections.defaultdict(list); codes=set()
for f in layer.getFeatures():
 c=str(f['bps_code']);assert c in mapping and c not in codes;codes.add(c); g=f.geometry();assert not g.isEmpty() and g.isGeosValid();groups[mapping[c]['legacy_display_code']].append((c,g,str(f['province'])))
assert set(mapping)==codes and len(groups)==34 and sorted(map(len,groups.values()))==[1]*32+[2,4]
features=[]
for pc,items in sorted(groups.items()):
 geom=QgsGeometry.unaryUnion([i[1] for i in items]);assert not geom.isEmpty() and geom.isGeosValid()
 if not geom.isMultipart():assert geom.convertToMultiType()
 assert geom.wkbType() in (Qgis.WkbType.Polygon,Qgis.WkbType.MultiPolygon)
 p=mapping[pc]['geography']; members=sorted(i[0] for i in items)
 features.append({'type':'Feature','properties':{'geography':p,'province':p,'legacy_display_code':pc,'bps_code':pc,'stable32':len(items)==1,'member_codes':members},'geometry':json.loads(geom.asJson(precision=12))})
out.write_text(json.dumps({'type':'FeatureCollection','features':features},ensure_ascii=False,separators=(',',':')))
check=QgsVectorLayer(str(out),'TMP ODbL analytical 34', 'ogr');assert check.isValid() and check.featureCount()==34
assert all(f.geometry().isGeosValid() and not f.geometry().isEmpty() and f.geometry().contains(f.geometry().pointOnSurface()) for f in check.getFeatures())
expected={r['geography'] for r in mapping.values()};assert {f['geography'] for f in check.getFeatures()}==expected
source_union=QgsGeometry.unaryUnion([f.geometry() for f in layer.getFeatures()]);out_union=QgsGeometry.unaryUnion([f.geometry() for f in check.getFeatures()])
delta=source_union.symDifference(out_union);diff=0 if delta.isEmpty() else delta.area();assert diff<1e-7,diff
qa={'source_file_sha256':sha(SRC),'output_sha256':sha(out),'source_count':38,'output_count':34,'valid_count':34,'stable32':32,'parent_merges':{'Papua Barat':['91','92'],'Papua':['94','95','96','97']},'wgs84_union_symmetric_difference_square_degrees':diff,'crs':'EPSG:4326','metric_fields':False,'BIG_geometry':False,'ODbL':'https://opendatacommons.org/licenses/odbl/1-0/'}
(B/'data/BOUNDARY_QA.json').write_text(json.dumps(qa,indent=2));print(json.dumps(qa,indent=2),flush=True);os._exit(0)

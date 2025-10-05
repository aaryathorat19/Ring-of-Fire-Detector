import ee
import geemap
import numpy as np
ee.Authenticate()
PROJECT_ID = 'nasa-sar-47'
ee.Initialize(project=PROJECT_ID) 
lat, lon = 37.75, 15.0
aoi = ee.Geometry.Point([lon, lat]).buffer(30000)
pre_start = '2021-02-01'
pre_end   = '2021-02-15'
post_start= '2021-03-01'
post_end  = '2021-03-15'
s1 = ee.ImageCollection('COPERNICUS/S1_GRD') \
         .filterBounds(aoi) \
         .filter(ee.Filter.eq('instrumentMode', 'IW')) \
         .filter(ee.Filter.eq('orbitProperties_pass', 'ASCENDING')) \
         .filter(ee.Filter.eq('resolution_meters', 10)) \
         .select(['VV', 'VH'])
pre_img = s1.filterDate(pre_start, pre_end).median()
post_img = s1.filterDate(post_start, post_end).median()
delta_VV = post_img.select('VV').subtract(pre_img.select('VV'))
delta_VH = post_img.select('VH').subtract(pre_img.select('VH'))
fcc_riddle_solver = delta_VV.rename('R') \
                      .addBands(post_img.select('VH').rename('G')) \
                      .addBands(pre_img.select('VV').rename('B'))
fcc_vis_params = {
    'min': [-4, -20, -20],
    'max': [5, 0, 0],
    'bands': ['R', 'G', 'B'],
    'gamma': 1.5
}
Map = geemap.Map(center=[lat, lon], zoom=10)
Map.addLayer(pre_img.select('VV'), {'min': -20, 'max': -5}, '1. Pre-Eruption VV (Baseline)')
Map.addLayer(post_img.select('VV'), {'min': -20, 'max': -5}, '2. Post-Eruption VV (State)')
Map.addLayer(delta_VV, {'min': -5, 'max': 5, 'palette': ['blue', 'white', 'red']}, '3. Delta VV Change (Red=New Roughness)')
Map.addLayer(fcc_riddle_solver, fcc_vis_params, '4. Dual-Pol FCC (Lava Flow Clue)')
Map.addLayer(aoi, {'opacity': 0.1}, 'AOI')
Map.add_layer_control() 
Map.add_legend(
    title="SAR FCC Clues", 
    labels=["Red: Increased Roughness (Lava)", "Green: Volume Scattering (Vegetation)", "Blue: Pre-Roughness (Old Lava/Ground)"], 
    colors=['#FF0000', '#00FF00', '#0000FF']
)
Map
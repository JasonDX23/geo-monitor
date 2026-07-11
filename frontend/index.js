import maplibregl from 'maplibre-gl';
import 'maplibre-gl/dist/maplibre-gl.css';
import LayerManager from 'maplibre-gl-layer-manager';
import 'maplibre-gl-layer-manager/src/layer-manager.css';
import { ParticleMotion, SmoothRaster } from 'mapbox-exif-layer';

// map container
var map = new maplibregl.Map({
    container: 'map',
    style: "https://tiles.openfreemap.org/styles/liberty",
    center: [0,0],
    zoom: 1
});
map.addControl(new maplibregl.GlobeControl(), 'top-right');

map.on("load", function () {
  // Create the layer manager
  const layerManager = new LayerManager({
    layers:[],
    title: "Panel",
    position: "top-left",
    collapsed: true,
  });

  // Add the control to the map
  map.addControl(layerManager, "top-left");

  // submarine-cables layer
    map.addSource('submarine-cables', {
            type: 'geojson',
            data:'/submarine_cables.json'
    });
    map.addLayer({
        id:'submarine-cables',
        type:'line',
        source:'submarine-cables',
        layout:{
            'visibility': 'none'
        },
        paint:{
            "line-color": '#3453fff1',
            "line-opacity": 1.0,
            "line-width":1
        }
    });

    layerManager.addLayer({
        id: 'submarine-cables',
        name: 'Submarine Cables',
        visible:false,
        opacity: 1.0
    })

    // GDACS layer
    map.addSource('gdacs-events', {
        type:'geojson',
        data:'https://www.gdacs.org/gdacsapi/api/Events/geteventlist/map'
    });
    map.addLayer({
        id:'gdacs-events',
        type:'circle',
        source:'gdacs-events',
        layout: {
            'visibility':'none'
        },
        paint: {
            'circle-radius':5,
            'circle-color': '#007cbf',
            'circle-opacity':0.8
        }
    });
    layerManager.addLayer({
        id: 'gdacs-events',
        name: 'Global Events',
        visible:false,
        opacity: 1.0
    })
    // Defining particle motion layer for wind
    const particleLayer = new ParticleMotion({
    id: 'wind-particle',
    source: './wind.jpeg',    // Alternatively, source can be a GeoTIFF file with .tif or .tiff file extension
    bounds: [-180,-90,180,90],
    color: [[0, [0, 195, 255]],
            [2, [0, 228, 248]],
            [4, [26, 255, 221]],
            [6, [53, 255, 194]],
            [8, [80, 255, 167]],
            [10, [109, 255, 138]],
            [12, [137, 255, 110]],
            [14, [165, 255, 82]],
            [16, [193, 255, 54]],
            [18, [219, 255, 27]],
            [20, [249, 243, 1]],
            [22, [255, 212, 0]],
            [24, [255, 182, 0]],
            [26, [255, 151, 0]],
            [28, [255, 120, 0]],
            [30, [255, 89, 0]],
            [32, [255, 55, 0]],
            [34, [255, 21, 0]],
            [36, [220, 0, 0]],
            [38, [182, 0, 0]],
            [40, [144, 0, 0]],
            [42, [128, 0, 0]]], 
    mapRuntime: 'maplibre',
    readyForDisplay: true,
    trailLength: 5,
    velocityFactor: 1.0,
    particleCount: 5000,
    trailSizeDecay: 0.9,
    });

    map.addLayer(particleLayer); 

    // Register with your LayerManager UI
    layerManager.addLayer({
        id: 'wind-particle',
        name: 'Global Winds',
        visible: false,
        opacity: 1.0
    });
    
    // LULC Layer from ESRI Living Atlas
    map.addSource('LULC-source', {
    type: 'raster',
    tiles: [
        'https://ic.imagery1.arcgis.com/arcgis/rest/services/Sentinel2_10m_LandCover/ImageServer/exportImage?bbox={bbox-epsg-3857}&bboxSR=3857&size=256%2C256&imageSR=3857&format=png32&f=image'
    ],
    tileSize: 256
    });

    map.addLayer({
        id: 'LULC',
        type: 'raster',
        source: 'LULC-source',
        layout: {
            visibility: 'none'
        },
        paint: {
            'raster-opacity': 1.0
        }
    });

    layerManager.addLayer({
        id: 'LULC',
        name: 'Land Use Land Cover',
        visible: false,
        opacity: 1.0
    });

    // Air Quality PM2.5
    map.addSource('pm2.5', {
        type: 'geojson',
        data: 'https://services9.arcgis.com/RHVPKKiFTONKtxq3/arcgis/rest/services/Air_Quality_PM25_Latest_Results/FeatureServer/0/query?where=1%3D1&outFields=*&f=geojson'
    });

    map.addLayer({
        id:'pm2.5',
        type:'circle',
        source:'pm2.5',
        layout: {
            visibility:'none'
        },
        paint: {
        'circle-radius': [
            'interpolate',
            ['linear'],
            ['get', 'value'],
            0, 5,     // At 0 PM2.5, radius is 5px
            50, 8,    // At 50 PM2.5, radius is 8px
            150, 14   // At 150+ PM2.5, radius is 14px
        ],
        
        // 2. Change color based on standard AQI breakdowns for PM2.5 (ug/m³)
        'circle-color': [
            'step',
            ['get', 'value'],
            '#00e400', // Default / Good (0 - 12)
            12.1, '#ffff00', // Moderate (12.1 - 35.4)
            35.5, '#ff7e00', // Unhealthy for Sensitive Groups (35.5 - 55.4)
            55.5, '#ff0000', // Unhealthy (55.5 - 150.4)
            150.5, '#8f3f97', // Very Unhealthy (150.5 - 250.4)
            250.5, '#7e0023'  // Hazardous (250.5+)
        ], // You can style this statically, or use expressions based on PM2.5 values later
        'circle-stroke-width': 0,
        // 'circle-stroke-color': '#ffffff'
        }
    });

    layerManager.addLayer({
        id: 'pm2.5',
        name: 'Air Quality PM2.5',
        visible: false,
        opacity: 1.0
    });

    map.addSource('metar',{
        type: 'geojson',
        data: 'http://127.0.0.1:8000/api/metar'
    });
    map.addLayer({
        id:'metar',
        type:'circle',
        source:'metar',
        layout: {
            'visibility':'none'
        },
        paint: {
            'circle-radius':5,
            'circle-color': '#007cbf',
            'circle-opacity':0.8
        }
    })
    layerManager.addLayer({
        id: 'metar',
        name: 'METAR',
        visible: false,
        opacity: 1.0
    });

    map.addSource('gdelt-events', {
        type: 'geojson',
        data: 'http://127.0.0.1:8000/api/gdelt/'
    })
    map.addLayer({
        id:'gdelt-events',
        type: 'circle',
        source:'gdelt-events',
        layout:{
            'visibility':'none'
        },
        paint: {
            'circle-radius':5,
            'circle-color': '#007cbf',
            'circle-opacity':0.8
        }
    });
    layerManager.addLayer({
        id: 'gdelt-events',
        name: 'World News',
        visible: false,
        opacity: 1.0
    });
});
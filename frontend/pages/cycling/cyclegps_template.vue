<template>
  <div class="bg-gray-100 font-sans leading-normal tracking-normal">
    <navbar />
    
    <main class="container mx-auto mt-1 mb-10 px-6 pb-6 pt-0 min-h-screen">
      <div class="h-9" aria-hidden="true"></div>
      <div class="bg-white pt-4 px-8 pb-8 rounded-lg shadow-xl text-center">
        <div class="flex flex-col sm:flex-row justify-between items-center mb-6">
          <div class="flex flex-col sm:flex-row items-center sm:items-end gap-2 sm:gap-4 mb-4 sm:mb-0">
            <h1 class="text-3xl font-extrabold text-gray-900">{{ pageTitle }}</h1>
            <span class="text-gray-600 font-medium text-lg sm:pb-1">
              總長度: {{ totalLengthStr }} | 總爬升: {{ totalAscentStr }}<template v-if="hasElevation"> | 總下降: {{ totalDescentStr }} | 坡度: {{ minSlopeStr }} ~ {{ maxSlopeStr }}</template>
            </span>
          </div>
          <a :href="gpxDownloadUrl" :download="`${routeId}.gpx`" class="bg-blue-500 hover:bg-blue-700 text-white font-bold py-2 px-4 rounded inline-flex items-center transition-colors shadow">
            <svg class="fill-current w-4 h-4 mr-2" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20">
              <path d="M13 8V2H7v6H2l8 8 8-8h-5zM0 18h20v2H0v-2z"/>
            </svg>
            <span>下載 GPX</span>
          </a>
        </div>
        
        <!-- Map and Elevation Container -->
        <div class="flex flex-col justify-center w-full space-y-3">
          <p class="text-xs text-gray-500 text-right">提示：點擊地圖即可啟用滑鼠滾輪縮放，滑鼠移出地圖後恢復頁面捲動</p>
          <div id="map" class="w-full h-[80vh] rounded-lg shadow-lg border border-gray-300 relative z-0"></div>
          <div v-show="hasElevation" id="elevation-div" class="w-full rounded-lg shadow-lg border border-gray-300 bg-white overflow-hidden"></div>
          <div v-if="!hasElevation" class="w-full rounded-lg border border-gray-200 bg-gray-50 py-3 text-sm text-gray-500">
            此 GPX 檔案無高程資料
          </div>
        </div>
      </div>
    </main>

    <footer />
  </div>
</template>

<script setup>
import { onMounted, onBeforeUnmount, ref } from 'vue';
import { useRoute } from 'vue-router';

const route = useRoute();
const routeId = route.query.route || 'route1-alpaca';
const routeOwner = typeof route.query.owner === 'string' ? route.query.owner : '';
const pageTitle = route.query.title || '草泥馬路線';

const totalLengthStr = ref('-- km');
const totalAscentStr = ref('-- m');
const totalDescentStr = ref('-- m');
const minSlopeStr = ref('-- %');
const maxSlopeStr = ref('-- %');
const hasElevation = ref(true);

useHead({
  title: pageTitle,
  link: [
    {
      rel: 'stylesheet',
      href: 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.css',
      integrity: 'sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=',
      crossorigin: ''
    },
    {
      rel: 'stylesheet',
      href: 'https://unpkg.com/@raruto/leaflet-elevation/dist/leaflet-elevation.min.css',
    }
  ],
  script: [
    {
      src: 'https://unpkg.com/leaflet@1.9.4/dist/leaflet.js',
      integrity: 'sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=',
      crossorigin: ''
    }
  ]
});

const apiBase = useRuntimeConfig().public.apiBase;
const gpxDownloadUrl = ref('');
let gpxBlobUrl = '';

onBeforeUnmount(() => {
  if (gpxBlobUrl) {
    URL.revokeObjectURL(gpxBlobUrl);
    gpxBlobUrl = '';
  }
});

const loadScript = (src) => {
  return new Promise((resolve, reject) => {
    if (document.querySelector(`script[src="${src}"]`)) {
      resolve();
      return;
    }
    const script = document.createElement('script');
    script.src = src;
    script.onload = resolve;
    script.onerror = reject;
    document.head.appendChild(script);
  });
};

onMounted(() => {
  // Check periodically until Leaflet is loaded
  const checkLeaflet = setInterval(async () => {
    if (window.L) {
      clearInterval(checkLeaflet);
      
      try {
        // Load D3, which is required by leaflet-elevation
        if (!window.d3) {
          await loadScript('https://unpkg.com/d3@7.9.0/dist/d3.min.js');
        }
        // Load leaflet-elevation
        if (!window.L.control || !window.L.control.elevation) {
          await loadScript('https://unpkg.com/@raruto/leaflet-elevation/dist/leaflet-elevation.min.js');
        }
        // Load leaflet-gpx to handle drawing the track cleanly
        if (!window.L.GPX) {
          await loadScript('https://cdnjs.cloudflare.com/ajax/libs/leaflet-gpx/1.7.0/gpx.min.js');
        }
        
        initMap();
      } catch (err) {
        console.error("Error loading scripts for elevation:", err);
      }
    }
  }, 100);
});

async function initMap() {
  const map = window.L.map('map', {
    scrollWheelZoom: false,
    wheelPxPerZoomLevel: 100 // Default is 60. 100 slows down zoom speed to 60%.
  }).setView([24.1477, 120.6736], 13); // Default map center

  map.on('click', () => {
    map.scrollWheelZoom.enable();
  });
  map.on('mouseout', () => {
    map.scrollWheelZoom.disable();
  });

  window.L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
  }).addTo(map);

  let gpxUrl = `${apiBase}/static/assets/cycling/cyclegps/${routeId}.gpx`;
  let gpxText = '';
  try {
    const token = localStorage.getItem('authToken');
    const params = new URLSearchParams({ route: String(routeId) });
    if (routeOwner) params.set('owner', routeOwner);
    const res = await fetch(`${apiBase}/users/cycling_routes/gpx?${params.toString()}`, {
      headers: token ? { 'Authorization': `Bearer ${token}` } : {}
    });
    if (res.ok) {
      gpxText = await res.text();
      const blob = new Blob([gpxText], { type: 'application/gpx+xml' });
      gpxBlobUrl = URL.createObjectURL(blob);
      gpxUrl = gpxBlobUrl;
      gpxDownloadUrl.value = gpxBlobUrl;
    } else {
      gpxDownloadUrl.value = gpxUrl;
    }
  } catch (err) {
    console.error('Failed to fetch user GPX:', err);
    gpxDownloadUrl.value = gpxUrl;
  }

  if (!gpxText) {
    try {
      const fallbackRes = await fetch(gpxUrl);
      if (fallbackRes.ok) {
        gpxText = await fallbackRes.text();
      }
    } catch (e) {
      console.error('Fallback GPX text fetch failed:', e);
    }
  }

  if (gpxText) {
    computeGpxStatsFromXml(gpxText);
  }

  // Draw track using leaflet-gpx
  new window.L.GPX(gpxUrl, {
    async: true,
    marker_options: {
      startIconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet-gpx/1.7.0/pin-icon-start.png',
      endIconUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet-gpx/1.7.0/pin-icon-end.png',
      shadowUrl: 'https://cdnjs.cloudflare.com/ajax/libs/leaflet-gpx/1.7.0/pin-shadow.png'
    },
    polyline_options: {
      color: 'blue',
      opacity: 0.75,
      weight: 5,
      lineCap: 'round'
    }
  }).on('loaded', function(e) {
    map.fitBounds(e.target.getBounds());
  }).addTo(map);
  
  // Set up elevation control chart
  const elevationControl = window.L.control.elevation({
    theme: "lightblue-theme",
    detached: true,
    elevationDiv: "#elevation-div",
    polyline: false, // We use leaflet-gpx to draw the line instead
    autohide: false,
    autofitBounds: false, // leaflet-gpx handles bounds
    position: "bottomleft",
    collapsed: false,
    margins: { top: 15, right: 20, bottom: 20, left: 45 },
    height: 150,
    useHeightIndicator: true, 
    summary: false, // Disable duplicate English summary block
    slope: false,
    downloadLink: false,
  }).addTo(map);

  elevationControl.on('eledata_loaded', function() {
    setTimeout(() => {
      window.dispatchEvent(new Event('resize'));
    }, 100);
  });

  elevationControl.load(gpxUrl);

  // Fix map rendering issues on client-side navigation (fixes grey tiles)
  setTimeout(() => {
    map.invalidateSize();
    window.dispatchEvent(new Event('resize'));
  }, 500);
}

function haversineMeters(lat1, lon1, lat2, lon2) {
  const R = 6371000;
  const toRad = (deg) => (deg * Math.PI) / 180;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) * Math.sin(dLon / 2);
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

function computeGpxStatsFromXml(gpxText) {
  try {
    const parser = new DOMParser();
    const xml = parser.parseFromString(gpxText, 'application/xml');
    let segmentNodes = Array.from(xml.getElementsByTagName('trkseg'));
    let pointTag = 'trkpt';
    if (segmentNodes.length === 0) {
      segmentNodes = Array.from(xml.getElementsByTagName('rte'));
      pointTag = 'rtept';
    }
    if (segmentNodes.length === 0) {
      segmentNodes = [xml.documentElement];
      pointTag = 'trkpt';
    }

    let totalDistanceM = 0;
    let ascend = 0;
    let descend = 0;
    let maxSlope = -Infinity;
    let minSlope = Infinity;
    let anyValidEle = false;
    const eleValues = new Set();

    const ELE_THRESHOLD = 22.1;
    const SLIDE_DIST_M = 400;

    for (const seg of segmentNodes) {
      const ptNodes = Array.from(seg.getElementsByTagName(pointTag));
      const segPoints = [];
      let segDistM = 0;

      for (const pt of ptNodes) {
        const lat = parseFloat(pt.getAttribute('lat'));
        const lon = parseFloat(pt.getAttribute('lon'));
        if (isNaN(lat) || isNaN(lon)) continue;

        if (segPoints.length > 0) {
          const prev = segPoints[segPoints.length - 1];
          segDistM += haversineMeters(prev.lat, prev.lon, lat, lon);
        }

        const eleNode = pt.getElementsByTagName('ele')[0];
        const ele = eleNode ? parseFloat(eleNode.textContent) : NaN;
        if (!isNaN(ele)) {
          eleValues.add(ele);
          if (ele !== 0) anyValidEle = true;
        }

        segPoints.push({ lat, lon, distM: segDistM, ele });
      }

      totalDistanceM += segDistM;

      const elePoints = segPoints.filter((p) => !isNaN(p.ele));
      if (elePoints.length > 1) {
        let lastPeak = elePoints[0].ele;
        let lastValley = elePoints[0].ele;

        for (let i = 1; i < elePoints.length; i++) {
          const z = elePoints[i].ele;
          if (z > lastPeak) {
            lastPeak = z;
            if (lastPeak - lastValley >= ELE_THRESHOLD) {
              ascend += lastPeak - lastValley;
              lastValley = lastPeak;
            }
          } else if (z < lastValley) {
            lastValley = z;
            if (lastPeak - lastValley >= ELE_THRESHOLD) {
              descend += lastPeak - lastValley;
              lastPeak = lastValley;
            }
          }
        }

        for (let i = 0; i < elePoints.length; i++) {
          let j = i + 1;
          while (j < elePoints.length && elePoints[j].distM - elePoints[i].distM < SLIDE_DIST_M) {
            j++;
          }
          if (j < elePoints.length) {
            const dx = elePoints[j].distM - elePoints[i].distM;
            if (dx >= 300) {
              const dz = elePoints[j].ele - elePoints[i].ele;
              const slope = (dz / dx) * 100;
              if (slope >= -45 && slope <= 45) {
                if (slope > maxSlope) maxSlope = slope;
                if (slope < minSlope) minSlope = slope;
              }
            }
          }
        }
      }
    }

    if (totalDistanceM > 0) {
      totalLengthStr.value = `${(totalDistanceM / 1000).toFixed(2)} km`;
    }

    if (!anyValidEle && eleValues.size <= 1) {
      hasElevation.value = false;
      totalAscentStr.value = '無高程資料';
      totalDescentStr.value = '無高程資料';
      minSlopeStr.value = '-- %';
      maxSlopeStr.value = '-- %';
      return;
    }

    hasElevation.value = true;
    totalAscentStr.value = `${Math.round(ascend).toLocaleString()} m`;
    totalDescentStr.value = `${Math.round(descend).toLocaleString()} m`;
    maxSlopeStr.value = `${(maxSlope === -Infinity ? 0 : maxSlope).toFixed(1)} %`;
    minSlopeStr.value = `${(minSlope === Infinity ? 0 : minSlope).toFixed(1)} %`;
  } catch (err) {
    console.error('Failed to parse GPX stats:', err);
  }
}
</script>

<style scoped>
/* Ensure map z-index is lower than dropdowns like navbar */
#map {
  z-index: 1;
}
/* Basic styling to ensure the elevation div aligns cleanly inside its card */
#elevation-div {
  min-height: 0;
}
:deep(.elevation-control.elevation),
:deep(.elevation-control svg) {
  width: 100% !important;
  max-width: 100% !important;
  display: block;
}
:deep(.elevation-control .elevation-download),
:deep(.elevation-control .download) {
  display: none !important;
}

/* Ensure the summary container aligns items horizontally */
:deep(.elevation-summary) {
  display: flex !important;
  flex-wrap: wrap;
  justify-content: center;
  gap: 1.5rem;
  padding-bottom: 0.5rem;
}

/* Ensure the individual stat blocks are nicely formatted */
:deep(.elevation-summary > span) {
  display: flex !important;
  flex-direction: row;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.95rem;
}

:deep(.summarylabel) {
  font-weight: bold;
  color: #4b5563; /* Tailwind gray-600 */
}

:deep(.summaryvalue) {
  font-weight: 600;
  color: #1f2937; /* Tailwind gray-800 */
}
</style>

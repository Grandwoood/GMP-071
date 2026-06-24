"""HTML шаблон главной страницы - обновленная web-версия"""

HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Метеостанция</title>
<style>
:root{
  --bg:#eceef1;
  --panel:#f5f6f8;
  --card:#ffffff;
  --border:#d4d8de;
  --text:#20252c;
  --muted:#67717d;
  --active:#dceeff;
  --accent:#274f9d;
  --ok:#16834c;
  --warn:#c27c1a;
  --bad:#b42318;
  --fz-xs:clamp(14px,0.92vw,17px);
  --fz-sm:clamp(16px,1.05vw,20px);
  --fz-md:clamp(18px,1.22vw,23px);
  --fz-lg:clamp(21px,1.45vw,28px);
  --fz-xl:clamp(28px,2.2vw,38px);
}
*{box-sizing:border-box}
html,body{height:100%}
body{
  margin:0;
  background:var(--bg);
  color:var(--text);
  font-family:Segoe UI, Tahoma, Arial, sans-serif;
  font-size:var(--fz-sm);
  overflow:hidden;
  display:flex;
  flex-direction:column;
}
.header-bar{
  display:flex;
  justify-content:space-between;
  align-items:center;
  gap:12px;
  padding:10px 14px;
  background:#dde4ec;
  border-bottom:1px solid var(--border);
  font-size:var(--fz-sm);
}
.header-title{font-weight:700;font-size:var(--fz-md)}
.header-meta{display:flex;gap:14px;flex-wrap:wrap;color:var(--muted);align-items:center}
.header-meta b{color:var(--text)}
.status-indicator{
  display:inline-flex;
  align-items:center;
  justify-content:center;
  width:28px;
  height:28px;
  border-radius:999px;
  border:2px solid rgba(32,37,44,.16);
  background:#fff;
  vertical-align:middle;
}
.status-dot{
  display:block;
  width:16px;
  height:16px;
  border-radius:999px;
  background:var(--ok);
  box-shadow:0 0 0 4px rgba(22,131,76,.14), 0 1px 3px rgba(0,0,0,.28);
}
.status-indicator-green .status-dot{background:var(--ok);box-shadow:0 0 0 4px rgba(22,131,76,.16),0 1px 3px rgba(0,0,0,.28)}
.status-indicator-yellow .status-dot{background:var(--warn);box-shadow:0 0 0 4px rgba(194,124,26,.18),0 1px 3px rgba(0,0,0,.28)}
.status-indicator-red .status-dot{background:var(--bad);box-shadow:0 0 0 4px rgba(180,35,24,.16),0 1px 3px rgba(0,0,0,.28)}
.nav-value .status-indicator{width:34px;height:34px;margin:0 auto}
.nav-value .status-dot{width:20px;height:20px}
.header-board-badge{
  display:inline-flex;
  align-items:center;
  gap:6px;
  padding:5px 10px;
  border:1px solid #bdd2ee;
  border-radius:999px;
  background:#eef6ff;
  color:#173b66;
  font-weight:700;
}
.tabs{
  display:flex;
  gap:6px;
  padding:8px 10px 0;
  background:#e9edf2;
  border-bottom:1px solid var(--border);
  flex-wrap:wrap;
}
.tab-btn{
  background:#f5f6f8;
  border:1px solid var(--border);
  border-bottom:none;
  padding:10px 14px;
  cursor:pointer;
  font-size:var(--fz-sm);
  border-top-left-radius:9px;
  border-top-right-radius:9px;
  color:var(--text);
}
.tab-btn.active{
  background:#fff;
  font-weight:700;
}
.content{
  flex:1 1 auto;
  min-height:0;
  padding:10px 10px 0;
  overflow:hidden;
}
.page{
  display:none;
  min-height:100%;
  overflow:hidden;
  background:#f1f3f6;
  border:1px solid var(--border);
  border-radius:12px;
  padding:10px;
}
.page.active{
  display:flex;
  justify-content:center;
  align-items:flex-start;
}
.footer-nav{
  flex:none;
  padding:0 10px 8px;
  background:var(--bg);
}
.footer-nav .group{margin-bottom:0}
.page-fit{
  transform-origin:top center;
  width:min(1920px, 100%);
  min-height:auto;
  flex:0 0 auto;
}
.page-fit.no-scale{
  zoom:1 !important;
  transform:none !important;
  width:100% !important;
}
.group{
  border:1px solid var(--border);
  background:var(--panel);
  padding:10px;
  margin-bottom:8px;
  border-radius:12px;
}
.group:last-child{margin-bottom:0}
.group-title{
  font-size:var(--fz-md);
  margin-bottom:10px;
  color:#314050;
  font-weight:700;
}
.group-title-row{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap}
.selected-board-badge{display:inline-flex;align-items:center;gap:6px;border:1px solid #bdd2ee;background:#eef6ff;color:#173b66;border-radius:999px;padding:6px 12px;font-size:var(--fz-sm);font-weight:700;white-space:nowrap}
.grid{
  display:grid;
  grid-template-columns:repeat(12, minmax(0, 1fr));
  gap:8px;
}
.card{
  border:1px solid var(--border);
  background:var(--card);
  padding:10px;
  min-height:88px;
  border-radius:12px;
  box-shadow:0 1px 2px rgba(0,0,0,.04);
}
.card.compact{min-height:unset}
.placeholder-note{
  color:var(--muted);
  line-height:1.5;
  font-size:var(--fz-sm);
}
.span-2{grid-column:span 2}
.span-3{grid-column:span 3}
.span-4{grid-column:span 4}
.span-5{grid-column:span 5}
.span-6{grid-column:span 6}
.span-7{grid-column:span 7}
.span-8{grid-column:span 8}
.span-9{grid-column:span 9}
.span-12{grid-column:span 12}
.param{
  display:flex;
  justify-content:space-between;
  gap:12px;
  align-items:center;
  padding:7px 0;
  border-bottom:1px dotted #d7dbe1;
  font-size:var(--fz-sm);
}
.param:last-child{border-bottom:none}
.param-name{color:#354150;font-size:var(--fz-sm)}
.param-value{font-weight:700;text-align:right;font-size:var(--fz-md)}
.nav-grid{
  display:grid;
  grid-template-columns:repeat(8,minmax(0,1fr));
  gap:8px;
}
.nav-box{
  border:1px solid var(--border);
  background:#fff;
  padding:7px;
  text-align:center;
  border-radius:10px;
}
.nav-label{
  font-size:var(--fz-xs);
  color:var(--muted);
  margin-bottom:6px;
}
.nav-value{
  font-size:clamp(18px,1.45vw,28px);
  font-weight:700;
  line-height:1.2;
}
.wind-svg{
  width:100%;
  height:clamp(210px, 26vh, 310px);
  min-height:210px;
  background:#ffffff;
  border:1px solid #cfd6df;
  border-radius:12px;
}
.wind-svg.compact{
  height:clamp(200px, 24vh, 290px);
  min-height:200px;
}
.chart-svg{
  width:100%;
  height:clamp(145px, 18vh, 225px);
  min-height:145px;
  background:#f8fafc;
  border:1px solid var(--border);
  border-radius:12px;
}
.vector-svg{
  width:100%;
  height:clamp(280px, 36vh, 460px);
  min-height:280px;
  background:#f8fafc;
  border:1px solid var(--border);
  border-radius:12px;
  cursor:grab;
  touch-action:none;
}
.vector-svg.dragging{cursor:grabbing}
.scene-toolbar{
  display:flex;
  justify-content:space-between;
  align-items:center;
  gap:10px;
  margin-bottom:8px;
  flex-wrap:wrap;
}
.scene-toolbar-left,
.scene-toolbar-right{
  display:flex;
  gap:8px;
  align-items:center;
  flex-wrap:wrap;
}
.scene-btn{
  border:1px solid var(--border);
  background:#fff;
  color:#213040;
  border-radius:8px;
  padding:8px 12px;
  font-size:var(--fz-sm);
  cursor:pointer;
}
.scene-btn:hover{background:#f3f7fc}
.scene-info{
  font-size:var(--fz-sm);
  color:#546170;
  background:#fff;
  border:1px solid var(--border);
  border-radius:8px;
  padding:8px 12px;
}
.scene-hint{
  margin-top:8px;
  color:#55616d;
  font-size:var(--fz-sm);
  line-height:1.45;
}
.kpi{
  font-size:clamp(30px, 2.6vw, 44px);
  font-weight:800;
  line-height:1.1;
}
.plot-caption{
  font-size:var(--fz-sm);
  color:#455160;
  margin-top:8px;
}
.mini-grid{
  display:grid;
  grid-template-columns:repeat(3,minmax(0,1fr));
  gap:8px;
}
.mini-card{
  border:1px solid var(--border);
  background:#fff;
  border-radius:10px;
  padding:8px;
}
.mini-label{font-size:var(--fz-xs);color:var(--muted);margin-bottom:6px}
.mini-value{font-size:clamp(22px,1.7vw,30px);font-weight:800}
.camera-controls {
  display:flex;
  gap:10px;
  margin-bottom:15px;
  flex-wrap:wrap;
}
.camera-controls button {
  padding:8px 16px;
  color:white;
  border:none;
  border-radius:6px;
  cursor:pointer;
  font-size:14px;
}
.camera-controls button:hover:not(:disabled) {filter:brightness(0.92)}
.camera-controls button:disabled {
  background:#cccccc !important;
  color:#666666 !important;
  cursor:not-allowed !important;
}
#cameraConnectBtn { background:#28a745; }
#cameraDisconnectBtn { background:#dc3545; }
#cameraRecordBtn { background:#28a745; }
#cameraStopRecordBtn { background:#dc3545; }
#cameraSnapshotBtn { background:#ffc107; color:#222; }
.camera-status {
  display:inline-block;
  padding:6px 10px;
  border-radius:6px;
  font-size:12px;
  font-weight:700;
  margin-bottom:10px;
}
.status-connected { background:#d4edda; color:#155724; }
.status-disconnected { background:#f8d7da; color:#721c24; }
.camera-stats {
  display:flex;
  gap:20px;
  margin-top:8px;
  padding:10px;
  background:#f8f9fa;
  border-radius:6px;
  font-size:12px;
  flex-wrap:wrap;
}
.camera-log {
  margin-top:15px;
  max-height:180px;
  overflow-y:auto;
  background:#f1f1f1;
  padding:10px;
  border-radius:6px;
  font-family:Consolas, monospace;
  font-size:11px;
}
.camera-log-entry {
  padding:2px 0;
  border-bottom:1px solid #ddd;
}
.log-info{color:#333}
.log-error{color:#dc3545}
.log-warning{color:#c27c1a}
.video-container {
  text-align:center;
  background:#000;
  border-radius:6px;
  overflow:hidden;
}
.video-container img {
  max-width:100%;
  max-height:60vh;
}
.logs-toolbar{
  display:flex;
  gap:8px;
  flex-wrap:wrap;
  align-items:center;
  margin-bottom:10px;
}
.logs-toolbar button,
.logs-toolbar select{
  height:36px;
  border:1px solid var(--border);
  background:white;
  padding:0 10px;
  border-radius:6px;
}
.logs-meta{font-size:var(--fz-sm);color:var(--muted);margin-bottom:8px}
.logs-browser{display:grid;grid-template-columns:minmax(520px,1fr) minmax(520px,1fr);gap:14px;align-items:start}
.logs-panel{background:white;border:1px solid var(--border);border-radius:12px;padding:12px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.logs-panel-title{font-size:var(--fz-md);font-weight:700;margin-bottom:10px}
.logs-breadcrumbs{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px}
.logs-crumb{border:1px solid var(--border);background:#fff;border-radius:999px;padding:6px 10px;font-size:13px;cursor:pointer}
.logs-crumb.active{background:var(--active);border-color:#b8cdf8;color:#16335f}
.logs-folders{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:10px;margin-bottom:12px}
.logs-folder-card{border:1px solid var(--border);border-radius:12px;padding:12px;background:linear-gradient(180deg,#fff 0%,#f9fbff 100%);cursor:pointer;transition:transform .15s ease, box-shadow .15s ease;text-align:left}
.logs-folder-card:hover{transform:translateY(-1px);box-shadow:0 2px 8px rgba(0,0,0,.06)}
.logs-folder-name{font-weight:700;font-size:var(--fz-md);margin-bottom:6px;word-break:break-word}
.logs-folder-meta{font-size:var(--fz-xs);color:var(--muted)}
.logs-empty{padding:16px 12px;border:1px dashed var(--border);border-radius:12px;color:var(--muted);background:#fafafa;font-size:14px}
.logs-table-wrap{max-height:380px;overflow:auto;border:1px solid var(--border);border-radius:10px}
.logs-table{
  width:100%;
  border-collapse:collapse;
  background:white;
}
.logs-table th,
.logs-table td{
  border-bottom:1px solid var(--border);
  padding:10px;
  text-align:left;
  font-size:var(--fz-sm);
  vertical-align:top;
}
.logs-table th{background:#f1f1f1;position:sticky;top:0;z-index:1}
.logs-row{cursor:pointer}
.logs-row:hover{background:#f8fbff}
.logs-row.selected{background:var(--active)}
.logs-name-btn{border:none;background:none;padding:0;font:inherit;color:#0b57d0;cursor:pointer;text-align:left}
.logs-path{font-family:Consolas, monospace;font-size:13px}
.logs-preview-head{display:flex;justify-content:space-between;gap:12px;align-items:flex-start;margin-bottom:8px;flex-wrap:wrap}
.logs-preview-title{font-weight:700;font-size:var(--fz-md)}
.logs-preview-meta{font-size:var(--fz-xs);color:var(--muted)}
.logs-preview{
  min-height:260px;
  max-height:520px;
  overflow:auto;
  white-space:pre-wrap;
  word-break:break-word;
  background:#0f172a;
  color:#e5e7eb;
  border-radius:10px;
  padding:12px;
  font-family:Consolas, monospace;
  font-size:13px;
  line-height:1.45;
}
.logs-warning{margin-bottom:8px;padding:8px 10px;border:1px solid #ffe1a6;background:#fff8e5;border-radius:8px;color:#805700;font-size:13px}
@media (max-width:1100px){.logs-browser{grid-template-columns:1fr}}
.badge{
  display:inline-block;
  padding:4px 8px;
  border-radius:999px;
  background:#eef4ff;
  color:#24427d;
  font-size:12px;
  font-weight:700;
}
@media (max-width:1600px){
  .nav-grid{grid-template-columns:repeat(4,minmax(0,1fr))}
}
@media (max-width:1400px){
  .grid{gap:10px}
}
@media (max-width:1200px){
  .span-2,.span-3,.span-4,.span-5,.span-6,.span-7,.span-8,.span-9{grid-column:span 12}
  .nav-grid{grid-template-columns:repeat(2,minmax(0,1fr))}
  .wind-svg{height:clamp(200px, 25vh, 290px);min-height:200px}
  .chart-svg{height:clamp(140px, 17vh, 205px);min-height:140px}
  .vector-svg{height:clamp(260px, 34vh, 400px);min-height:260px}
}
@media (max-width:820px){
  .tabs{gap:8px;padding:10px 10px 0}
  .tab-btn{width:100%;text-align:left}
  .content{padding:10px 10px 0}
  .page{padding:10px}
  .nav-grid{grid-template-columns:repeat(1,minmax(0,1fr))}
  .wind-svg{height:210px;min-height:210px}
  .chart-svg{height:145px;min-height:145px}
  .vector-svg{height:260px;min-height:260px}
}

.profile-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:10px}
.profile-card{border:1px solid var(--border);background:#fff;border-radius:12px;padding:10px;min-height:88px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.profile-depth{font-size:13px;color:#516072;margin-bottom:8px;font-weight:700}
.profile-temp{font-size:clamp(22px,2.1vw,32px);font-weight:800;line-height:1.05;color:#1e2d3d}
.profile-meta{font-size:12px;color:var(--muted);margin-top:6px}
.profile-chart-svg{width:100%;height:min(32vh,290px);min-height:240px;background:#f8fafc;border:1px solid var(--border);border-radius:12px}
.buoy-grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:8px}
.buoy-card{border:1px solid var(--border);background:#fff;padding:10px;min-height:92px;border-radius:12px;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.buoy-card .kpi{font-size:clamp(20px,1.7vw,28px);word-break:break-word;line-height:1.12}
.buoy-note{font-size:14px;line-height:1.45;color:#5b6774}
.footer-nav.hidden{display:none}
.page[data-no-fit="1"]{overflow:hidden}
.page[data-no-fit="1"] .page-fit{transform:none!important;width:100%!important;min-height:auto!important}

/* Полноэкранная компоновка для основных рабочих вкладок.
   Без общего масштабирования: виджеты занимают всю доступную ширину и высоту. */
.page[data-fill-screen="1"]{
  height:100%;
  min-height:0;
}
.page[data-fill-screen="1"].active{
  justify-content:stretch;
  align-items:stretch;
}
.page[data-fill-screen="1"] .page-fit{
  width:100% !important;
  height:100% !important;
  min-height:0 !important;
  flex:1 1 auto;
  transform:none !important;
  zoom:1 !important;
  margin-left:0 !important;
  margin-right:0 !important;
  display:flex;
  flex-direction:column;
}
.page[data-fill-screen="1"] .group{
  flex:1 1 auto;
  height:100%;
  min-height:0;
  margin-bottom:0;
  display:flex;
  flex-direction:column;
}
.page[data-fill-screen="1"] .grid{
  flex:1 1 auto;
  height:100%;
  min-height:0;
}
.page[data-fill-screen="1"] .card{
  min-height:0;
  overflow:hidden;
  display:flex;
  flex-direction:column;
}
#main_tab .group,
#wind_tab .group{padding:8px}
#main_tab .card,
#wind_tab .card{padding:8px}
#main_tab .group-title,
#wind_tab .group-title{margin-bottom:6px}
#main_tab .param,
#wind_tab .param{padding:5px 0}
#main_tab .main-full-grid{
  grid-template-columns:repeat(12,minmax(0,1fr));
  grid-template-rows:minmax(0,0.95fr) minmax(0,1.2fr) minmax(0,0.85fr);
  align-items:stretch;
}
#main_tab .main-full-grid > .card:nth-child(-n+3){grid-row:1}
#main_tab .main-full-grid > .card:nth-child(4),
#main_tab .main-full-grid > .card:nth-child(5){grid-row:2}
#main_tab .main-full-grid > .card:nth-child(6){grid-row:3}
#main_tab .wind-svg,
#main_tab .chart-svg{
  flex:1 1 auto;
  height:100%;
  min-height:0;
}
#main_tab .plot-caption{flex:0 0 auto;margin-top:4px}
#wind_tab .wind-full-grid{
  grid-template-columns:repeat(12,minmax(0,1fr));
  grid-template-rows:minmax(0,1fr) minmax(0,1.25fr);
  align-items:stretch;
}
#wind_tab .wind-full-grid > .card:nth-child(1),
#wind_tab .wind-full-grid > .card:nth-child(2){grid-row:1}
#wind_tab .wind-summary-card{
  grid-column:span 4 !important;
  grid-row:2;
}
#wind_tab .wind-scene-card{
  grid-column:span 8 !important;
  grid-row:2;
}
#wind_tab .wind-svg,
#wind_tab .vector-svg{
  flex:1 1 auto;
  height:100%;
  min-height:0;
}
#wind_tab .mini-grid{
  flex:1 1 auto;
  min-height:0;
  grid-template-columns:1fr !important;
  overflow:hidden;
}
#wind_tab .mini-card{min-height:0;overflow:hidden}
#wind_tab .scene-toolbar{margin-bottom:6px}
#wind_tab .scene-hint{margin-top:6px;font-size:var(--fz-xs);line-height:1.25}
@media (max-aspect-ratio: 4/3){
  #main_tab .main-full-grid{
    grid-template-rows:minmax(0,1.05fr) minmax(0,1.1fr) minmax(0,0.8fr);
  }
  #wind_tab .wind-full-grid{
    grid-template-rows:minmax(0,0.9fr) minmax(0,1.25fr);
  }
  #wind_tab .wind-summary-card{grid-column:span 5 !important}
  #wind_tab .wind-scene-card{grid-column:span 7 !important}
}
.kn-page-fit{height:100%;min-height:0}
.kn-shell{display:flex;flex-direction:column;height:100%;min-height:0}
.kn-toolbar{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px}
.kn-toolbar-actions{display:flex;gap:8px;flex-wrap:wrap}
.kn-subtabs{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px}
.kn-subtab-btn{border:1px solid var(--border);background:#fff;border-radius:8px;padding:7px 12px;font-size:13px;cursor:pointer}
.kn-subtab-btn.active{background:var(--active);border-color:#b8cdf8;color:#16335f;font-weight:700}
.kn-panels{flex:1;min-height:0}
.kn-panel{display:none;height:100%;overflow:auto;padding-right:4px}
.kn-panel.active{display:block}
.kn-form-grid{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:10px}
.kn-field{grid-column:span 3;display:flex;flex-direction:column;gap:6px}
.kn-field.span-4{grid-column:span 4}
.kn-field.span-6{grid-column:span 6}
.kn-field.span-8{grid-column:span 8}
.kn-field.span-12{grid-column:span 12}
.kn-field label{font-size:12px;font-weight:600;color:#405062}
.kn-input,.kn-select,.kn-output{width:100%;border:1px solid var(--border);background:#fff;border-radius:8px;padding:8px 10px;font:inherit;color:var(--text)}
.kn-input[readonly]{background:#f8fafc;color:#475467}
.kn-inline-note{font-size:12px;color:var(--muted)}
.kn-group{margin-bottom:12px}
.kn-output{min-height:220px;resize:vertical;font-family:Consolas, monospace;line-height:1.45}
.kn-output-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:10px}
@media (max-width:1400px){.profile-grid{grid-template-columns:repeat(4,minmax(0,1fr))}}
@media (max-width:1200px){.kn-field,.kn-field.span-4,.kn-field.span-6,.kn-field.span-8{grid-column:span 6}}
@media (max-width:1100px){.profile-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media (max-width:800px){.kn-field,.kn-field.span-4,.kn-field.span-6,.kn-field.span-8,.kn-field.span-12{grid-column:span 12}}

</style>
</head>
<body>

<div class="header-bar">
  <div class="header-title">Веб-панель метеостанции</div>
  <div class="header-meta">
    <span><b>LAN:</b> <span id="lanUrl">—</span></span>
    <span><b>Станция:</b> <span id="headerStation">—</span></span>
    <span><b>Статус:</b> <span id="headerStatus" class="status-indicator status-indicator-green" title="Все датчики: данные есть" aria-label="Все датчики: данные есть"><span class="status-dot" aria-hidden="true"></span></span></span>
    <span class="header-board-badge"><b>Рабочий борт:</b> <span id="headerSelectedBoard">—</span></span>
    <span><b>Обновлено:</b> <span id="headerUpdated">—</span></span>
  </div>
</div>

<div class="tabs">
  <button class="tab-btn active" data-tab="main_tab">Основной</button>
  <button class="tab-btn" data-tab="actino_tab">Актинометрический комплекс</button>
  <button class="tab-btn" data-tab="wind_tab">3D ветер</button>
  <button class="tab-btn" data-tab="dust_tab">Анализатор пыли</button>
  <button class="tab-btn" data-tab="aerology_tab">Аэрология</button>
  <button class="tab-btn" data-tab="spectrometer_tab">Спектрометр</button>
  <button class="tab-btn" data-tab="thermoprofile_tab">Температурный профилометр</button>
  <button class="tab-btn" data-tab="buoys_tab">Волномерные буи</button>
  <button class="tab-btn" data-tab="hydro_tab">Гидрометрический комплекс</button>
  <button class="tab-btn" data-tab="thermocable_tab">Термокоса</button>
  <button class="tab-btn" data-tab="camera_tab">Видеонаблюдение</button>
  <button class="tab-btn" data-tab="kn01_tab">КН-01С</button>
  <button class="tab-btn" data-tab="logs_tab">Логи</button>
</div>

<div class="content">

  <section id="main_tab" class="page active" data-fill-screen="1">
    <div class="page-fit">
      <div class="group">
        <div class="group-title group-title-row"><span>Основное окно</span><span class="selected-board-badge">Рабочий борт: <b id="mainSelectedBoardTop">—</b></span></div>
        <div class="grid main-full-grid">
          <div class="card span-5">
            <div class="group-title">Атмосферные параметры</div>
            <div class="param"><span class="param-name">Используемый борт</span><span class="param-value" id="main_selected_board">—</span></div>
            <div class="param"><span class="param-name">Температура воздуха</span><span class="param-value" id="main_temperature_air">—</span></div>
            <div class="param"><span class="param-name">Влажность</span><span class="param-value" id="main_humidity">—</span></div>
            <div class="param"><span class="param-name">Точка росы</span><span class="param-value" id="main_dew_point">—</span></div>
            <div class="param"><span class="param-name">Видимость</span><span class="param-value" id="main_visibility_m">—</span></div>
            <div class="param"><span class="param-name">Осадки</span><span class="param-value" id="main_rain_snow">—</span></div>
            <div class="param"><span class="param-name">Температура жидкости за бортом</span><span class="param-value" id="main_water_temp">—</span></div>
          </div>

          <div class="card span-4">
            <div class="group-title">Давление</div>
            <div class="param"><span class="param-name">QNH</span><span class="param-value" id="main_qnh">—</span></div>
            <div class="param"><span class="param-name">QFE</span><span class="param-value" id="main_qfe">—</span></div>
            <div class="param"><span class="param-name">Pressure</span><span class="param-value" id="main_pressure_hpa">—</span></div>
            <div class="param"><span class="param-name">Тенденция</span><span class="param-value" id="main_pressure_trend">—</span></div>
          </div>

          <div class="card span-3">
            <div class="group-title">Высота облаков</div>
            <div class="param"><span class="param-name">НГО 1</span><span class="param-value" id="main_cloud_1">—</span></div>
            <div class="param"><span class="param-name">НГО 2</span><span class="param-value" id="main_cloud_2">—</span></div>
            <div class="param"><span class="param-name">НГО 3</span><span class="param-value" id="main_cloud_3">—</span></div>
          </div>

          <div class="card span-6">
            <div class="group-title">Кажущийся ветер</div>
            <svg id="windSvgApparentMain" class="wind-svg" viewBox="-170 -170 340 340"></svg>
            <div class="plot-caption" id="wind_apparent_brief_main">—</div>
          </div>

          <div class="card span-6">
            <div class="group-title">Истинный ветер</div>
            <svg id="windSvgTrueMain" class="wind-svg" viewBox="-170 -170 340 340"></svg>
            <div class="plot-caption" id="wind_true_brief_main">—</div>
          </div>

          <div class="card span-12">
            <div class="group-title">Барическая тенденция</div>
            <div class="param"><span class="param-name">Текущее значение</span><span class="param-value" id="main_pressure_trend_big">—</span></div>
            <svg id="pressureTrendSvgMain" class="chart-svg" viewBox="0 0 600 210"></svg>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section id="actino_tab" class="page">
    <div class="page-fit">
      <div class="group">
        <div class="group-title">Актинометрический комплекс</div>
        <div class="grid">
          <div class="card span-4">
            <div class="group-title">Левый борт</div>
            <div class="param"><span class="param-name">Пиранометр</span><span class="param-value" id="act_left_pyr">—</span></div>
            <div class="param"><span class="param-name">DSRC3 прямой</span><span class="param-value" id="act_left_dsrc3_direct">—</span></div>
            <div class="param"><span class="param-name">DSRC3 обратный</span><span class="param-value" id="act_left_dsrc3_reverse">—</span></div>
            <div class="param"><span class="param-name">Длинноволновая</span><span class="param-value" id="act_left_longwave">—</span></div>
            <div class="param"><span class="param-name">DFARC</span><span class="param-value" id="act_left_dfarc">—</span></div>
          </div>
          <div class="card span-4">
            <div class="group-title">Правый борт</div>
            <div class="param"><span class="param-name">Пиранометр</span><span class="param-value" id="act_right_pyr">—</span></div>
            <div class="param"><span class="param-name">DSRC3 прямой</span><span class="param-value" id="act_right_dsrc3_direct">—</span></div>
            <div class="param"><span class="param-name">DSRC3 обратный</span><span class="param-value" id="act_right_dsrc3_reverse">—</span></div>
            <div class="param"><span class="param-name">Длинноволновая</span><span class="param-value" id="act_right_longwave">—</span></div>
            <div class="param"><span class="param-name">DFARC</span><span class="param-value" id="act_right_dfarc">—</span></div>
          </div>
          <div class="card span-4">
            <div class="group-title">Общие параметры</div>
            <div class="param"><span class="param-name">UV index</span><span class="param-value" id="act_uv_index_common">—</span></div>
            <div class="param"><span class="param-name">UV radiation</span><span class="param-value" id="act_uv_w_common">—</span></div>
            <div class="param"><span class="param-name">UV micro</span><span class="param-value" id="act_uv_micro_common">—</span></div>
            <div class="param"><span class="param-name">Статус</span><span class="param-value"><span class="badge">ONLINE</span></span></div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section id="wind_tab" class="page" data-fill-screen="1">
    <div class="page-fit">
      <div class="group">
        <div class="group-title group-title-row"><span>3D ветер</span><span class="selected-board-badge">Рабочий борт: <b id="windSelectedBoardTop">—</b></span></div>
        <div class="grid wind-full-grid">
          <div class="card span-6">
            <div class="group-title">Левый борт</div>
            <svg id="windSvgSensor1" class="wind-svg" viewBox="-170 -170 340 340"></svg>
            <div class="plot-caption" id="wind_sensor1_brief">—</div>
          </div>
          <div class="card span-6">
            <div class="group-title">Правый борт</div>
            <svg id="windSvgSensor2" class="wind-svg" viewBox="-170 -170 340 340"></svg>
            <div class="plot-caption" id="wind_sensor2_brief">—</div>
          </div>
          <div class="card span-12 wind-summary-card">
            <div class="group-title">Сводка 3D вектора по бортам</div>
            <div class="mini-grid" style="grid-template-columns:repeat(2,minmax(0,1fr));">
              <div class="mini-card">
                <div class="group-title" style="margin-bottom:6px;">Левый борт</div>
                <div class="param"><span class="param-name">X</span><span class="param-value" id="wind_left_x">—</span></div>
                <div class="param"><span class="param-name">Y</span><span class="param-value" id="wind_left_y">—</span></div>
                <div class="param"><span class="param-name">Z</span><span class="param-value" id="wind_left_z">—</span></div>
              </div>
              <div class="mini-card">
                <div class="group-title" style="margin-bottom:6px;">Правый борт</div>
                <div class="param"><span class="param-name">X</span><span class="param-value" id="wind_right_x">—</span></div>
                <div class="param"><span class="param-name">Y</span><span class="param-value" id="wind_right_y">—</span></div>
                <div class="param"><span class="param-name">Z</span><span class="param-value" id="wind_right_z">—</span></div>
              </div>
            </div>
          </div>
          <div class="card span-12 wind-scene-card">
            <div class="group-title">Интерактивная 3D визуализация</div>
            <div class="scene-toolbar">
              <div class="scene-toolbar-left">
                <button type="button" class="scene-btn" data-scene-action="reset">Сброс вида</button>
                <button type="button" class="scene-btn" data-scene-action="top">Вид сверху</button>
                <button type="button" class="scene-btn" data-scene-action="side">Вид сбоку</button>
              </div>
              <div class="scene-toolbar-right">
                <span class="scene-info">Рабочий борт: <b id="windSelectedBoardScene">—</b></span>
                <span class="scene-info">Азимут: <b id="sceneYaw">—</b></span>
                <span class="scene-info">Наклон: <b id="scenePitch">—</b></span>
                <span class="scene-info">Масштаб: <b id="sceneZoom">—</b></span>
              </div>
            </div>
            <svg id="wind3dSvg" class="vector-svg" viewBox="0 0 640 360"></svg>
            <div class="scene-hint">
              Потяните мышью или пальцем, чтобы вращать сцену. Колесо мыши меняет масштаб.
              В сцене показаны только два 3D-вектора: синий — левый борт, зелёный — правый борт.
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section id="dust_tab" class="page">
    <div class="page-fit">
      <div class="group">
        <div class="group-title">Анализатор пыли</div>
        <div class="grid">
          <div class="card span-2"><div class="group-title">PM1</div><div class="kpi" id="dust_pm1">—</div></div>
          <div class="card span-2"><div class="group-title">PM2.5</div><div class="kpi" id="dust_pm25">—</div></div>
          <div class="card span-2"><div class="group-title">PM10</div><div class="kpi" id="dust_pm10">—</div></div>
          <div class="card span-2"><div class="group-title">TSP</div><div class="kpi" id="dust_tsp">—</div></div>
          <div class="card span-2"><div class="group-title">Статус</div><div class="kpi" id="dust_status">—</div></div>
          <div class="card span-2"><div class="group-title">Видимость</div><div class="kpi" id="dust_visibility">—</div></div>
          <div class="card span-12 compact"><div class="group-title">Примечание</div><div class="placeholder-note" id="dust_note">—</div></div>
        </div>
      </div>
    </div>
  </section>

  <section id="aerology_tab" class="page">
    <div class="page-fit">
      <div class="group">
        <div class="group-title">Аэрология</div>
        <div class="grid">
          <div class="card span-2"><div class="group-title">T на 2 м</div><div class="kpi" id="aero_t2">—</div></div>
          <div class="card span-2"><div class="group-title">T на 10 м</div><div class="kpi" id="aero_t10">—</div></div>
          <div class="card span-2"><div class="group-title">T на 50 м</div><div class="kpi" id="aero_t50">—</div></div>
          <div class="card span-2"><div class="group-title">RH на 50 м</div><div class="kpi" id="aero_h50">—</div></div>
          <div class="card span-2"><div class="group-title">Сдвиг ветра</div><div class="kpi" id="aero_shear">—</div></div>
          <div class="card span-2"><div class="group-title">Граница слоя</div><div class="kpi" id="aero_layer">—</div></div>
          <div class="card span-12 compact"><div class="group-title">Примечание</div><div class="placeholder-note" id="aero_note">—</div></div>
        </div>
      </div>
    </div>
  </section>

  <section id="spectrometer_tab" class="page">
    <div class="page-fit">
      <div class="group">
        <div class="group-title">Спектрометр</div>
        <div class="grid">
          <div class="card span-2"><div class="group-title">Канал A</div><div class="kpi" id="spec_a">—</div></div>
          <div class="card span-2"><div class="group-title">Канал B</div><div class="kpi" id="spec_b">—</div></div>
          <div class="card span-2"><div class="group-title">Канал C</div><div class="kpi" id="spec_c">—</div></div>
          <div class="card span-2"><div class="group-title">Пик</div><div class="kpi" id="spec_peak">—</div></div>
          <div class="card span-2"><div class="group-title">UV</div><div class="kpi" id="spec_uv">—</div></div>
          <div class="card span-2"><div class="group-title">Статус</div><div class="kpi" id="spec_status">—</div></div>
          <div class="card span-12 compact"><div class="group-title">Описание</div><div class="placeholder-note" id="spec_note">—</div></div>
        </div>
      </div>
    </div>
  </section>

  <section id="thermoprofile_tab" class="page">
    <div class="page-fit">
      <div class="group">
        <div class="group-title">Температурный профилометр</div>
        <div class="profile-grid">
          <div class="profile-card"><div class="profile-depth">0 м</div><div class="profile-temp" id="tp_t0">—</div><div class="profile-meta">Поверхность</div></div>
          <div class="profile-card"><div class="profile-depth">100 м</div><div class="profile-temp" id="tp_t100">—</div><div class="profile-meta">Слой 100 м</div></div>
          <div class="profile-card"><div class="profile-depth">200 м</div><div class="profile-temp" id="tp_t200">—</div><div class="profile-meta">Слой 200 м</div></div>
          <div class="profile-card"><div class="profile-depth">300 м</div><div class="profile-temp" id="tp_t300">—</div><div class="profile-meta">Слой 300 м</div></div>
          <div class="profile-card"><div class="profile-depth">400 м</div><div class="profile-temp" id="tp_t400">—</div><div class="profile-meta">Слой 400 м</div></div>
          <div class="profile-card"><div class="profile-depth">500 м</div><div class="profile-temp" id="tp_t500">—</div><div class="profile-meta">Слой 500 м</div></div>
          <div class="profile-card"><div class="profile-depth">600 м</div><div class="profile-temp" id="tp_t600">—</div><div class="profile-meta">Слой 600 м</div></div>
          <div class="profile-card"><div class="profile-depth">700 м</div><div class="profile-temp" id="tp_t700">—</div><div class="profile-meta">Слой 700 м</div></div>
          <div class="profile-card"><div class="profile-depth">800 м</div><div class="profile-temp" id="tp_t800">—</div><div class="profile-meta">Слой 800 м</div></div>
          <div class="profile-card"><div class="profile-depth">900 м</div><div class="profile-temp" id="tp_t900">—</div><div class="profile-meta">Слой 900 м</div></div>
          <div class="profile-card"><div class="profile-depth">1000 м</div><div class="profile-temp" id="tp_t1000">—</div><div class="profile-meta">Слой 1000 м</div></div>
          <div class="profile-card"><div class="profile-depth">Средний градиент</div><div class="profile-temp" id="tp_grad">—</div><div class="profile-meta">На 100 м</div></div>
        </div>
        <div class="card span-12" style="margin-top:10px;">
          <div class="group-title">График температуры по высоте</div>
          <svg id="tpProfileSvg" class="profile-chart-svg" viewBox="0 0 720 320"></svg>
          <div class="plot-caption">Профиль температуры от 0 до 1000 м с шагом 100 м.</div>
        </div>
      </div>
    </div>
  </section>

  <section id="buoys_tab" class="page">
    <div class="page-fit">
      <div class="group">
        <div class="group-title">Волномерные буи</div>
        <div class="buoy-grid">
          <div class="buoy-card span-3"><div class="group-title">Время сбора данных</div><div class="kpi" id="buoy_collection_time">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Долгота</div><div class="kpi" id="buoy_longitude">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Широта</div><div class="kpi" id="buoy_latitude">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Направление волн</div><div class="kpi" id="buoy_wave_direction">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Напряжение</div><div class="kpi" id="buoy_voltage">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Температура</div><div class="kpi" id="buoy_temperature">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Время автономной работы</div><div class="kpi" id="buoy_autonomy_time_hours">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Период зыби</div><div class="kpi" id="buoy_swell_wave_period">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Высота зыби</div><div class="kpi" id="buoy_swell_wave_height">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Средний период волны</div><div class="kpi" id="buoy_mean_wave_period">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Средняя высота волны</div><div class="kpi" id="buoy_mean_wave_height">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Максимальный период волны</div><div class="kpi" id="buoy_max_wave_period">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Максимальная высота волны</div><div class="kpi" id="buoy_max_wave_height">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Период 1/10 волн</div><div class="kpi" id="buoy_one_tenth_wave_period">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Высота 1/10 волн</div><div class="kpi" id="buoy_one_tenth_wave_height">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Период 1/3 волн</div><div class="kpi" id="buoy_one_third_wave_period">—</div></div>
          <div class="buoy-card span-3"><div class="group-title">Высота 1/3 волн</div><div class="kpi" id="buoy_one_third_wave_height">—</div></div>
        </div>
      </div>
    </div>
  </section>

  <section id="hydro_tab" class="page">
    <div class="page-fit">
      <div class="group">
        <div class="group-title">Гидрометрический комплекс</div>
        <div class="grid">
          <div class="card span-3"><div class="group-title">Статус</div><div class="kpi" id="hydro_status">—</div></div>
          <div class="card span-3"><div class="group-title">Высота волны</div><div class="kpi" id="hydro_wave">—</div></div>
          <div class="card span-3"><div class="group-title">Температура воды</div><div class="kpi" id="hydro_temp">—</div></div>
          <div class="card span-3"><div class="group-title">Батарея</div><div class="kpi" id="hydro_battery">—</div></div>
          <div class="card span-12 compact"><div class="group-title">Примечание</div><div id="hydro_note">—</div></div>
        </div>
      </div>
    </div>
  </section>

  <section id="thermocable_tab" class="page">
    <div class="page-fit">
      <div class="group">
        <div class="group-title">Термокоса</div>
        <div class="mini-grid">
          <div class="mini-card"><div class="mini-label">Канал 1</div><div class="mini-value" id="tc_1">—</div></div>
          <div class="mini-card"><div class="mini-label">Канал 2</div><div class="mini-value" id="tc_2">—</div></div>
          <div class="mini-card"><div class="mini-label">Канал 3</div><div class="mini-value" id="tc_3">—</div></div>
          <div class="mini-card"><div class="mini-label">Канал 4</div><div class="mini-value" id="tc_4">—</div></div>
          <div class="mini-card"><div class="mini-label">Среднее</div><div class="mini-value" id="tc_avg">—</div></div>
          <div class="mini-card"><div class="mini-label">Статус</div><div class="mini-value" id="tc_status">—</div></div>
        </div>
      </div>
    </div>
  </section>

  <section id="camera_tab" class="page">
    <div class="page-fit">
      <div class="group">
        <div class="group-title">IP Камера - Видеонаблюдение</div>
        <div class="camera-controls">
          <button id="cameraConnectBtn" onclick="connectCamera()">Подключиться</button>
          <button id="cameraDisconnectBtn" onclick="disconnectCamera()" disabled>Отключиться</button>
          <button id="cameraRecordBtn" onclick="startRecording()" disabled>Запись</button>
          <button id="cameraStopRecordBtn" onclick="stopRecording()" disabled>Остановить запись</button>
          <button id="cameraSnapshotBtn" onclick="takeSnapshot()" disabled>Снимок</button>
        </div>
      </div>

      <div class="group compact" style="margin-top:10px;">
        <div style="display:flex;gap:15px;align-items:center;flex-wrap:wrap;">
          <div>
            <label style="font-size:12px;">Длительность записи:</label>
            <select id="recordingDuration" style="margin-left:5px;padding:5px;">
              <option value="60">1 минута</option>
              <option value="180">3 минуты</option>
              <option value="300" selected>5 минут</option>
              <option value="600">10 минут</option>
              <option value="900">15 минут</option>
              <option value="1800">30 минут</option>
              <option value="3600">1 час</option>
              <option value="0">Бесконечно</option>
            </select>
          </div>
          <div><button onclick="applyRecordingDuration()" style="padding:5px 10px;background:#17a2b8;border:none;border-radius:6px;color:#fff;">Применить</button></div>
          <div id="recordingTimerInfo" style="font-size:12px;color:#dc3545;"></div>
        </div>
      </div>

      <div id="cameraStatus" class="camera-status status-disconnected">Статус: Не подключено</div>

      <div class="video-container">
        <img id="videoStream" src="" alt="Видеопоток" style="width:100%;max-width:900px;background:#000;">
      </div>

      <div class="camera-stats" id="cameraStats">
        <span>Разрешение: --</span>
        <span>FPS: --</span>
        <span>Запись: Нет</span>
        <span id="recordingTimer"></span>
      </div>

      <div class="camera-log" id="cameraLog">
        <div class="camera-log-entry log-info">Логи камеры будут отображаться здесь...</div>
      </div>
    </div>
  </section>

  <section id="kn01_tab" class="page" data-no-fit="1">
    <div class="page-fit kn-page-fit">
      <div class="group kn-shell">
        <div class="kn-toolbar">
          <div>
            <div class="group-title">КН-01С</div>
            <div class="kn-inline-note">Веб-версия формы по окну KN01Window: разделы 0, 1 и 2 плюс генерация кода.</div>
          </div>
          <div class="kn-toolbar-actions">
            <button type="button" class="scene-btn" onclick="fillKnDefaultsFromCurrentState()">Заполнить по текущим данным</button>
            <button type="button" class="scene-btn" onclick="generateKnCode()">Сформировать код</button>
            <button type="button" class="scene-btn" onclick="downloadKnCode()">Скачать TXT</button>
          </div>
        </div>

        <div class="kn-subtabs">
          <button type="button" class="kn-subtab-btn active" data-kn-tab="kn_s0">Раздел 0</button>
          <button type="button" class="kn-subtab-btn" data-kn-tab="kn_s1">Раздел 1</button>
          <button type="button" class="kn-subtab-btn" data-kn-tab="kn_s2">Раздел 2</button>
          <button type="button" class="kn-subtab-btn" data-kn-tab="kn_code">Код</button>
        </div>

        <div class="kn-panels">
          <div class="kn-panel active" data-kn-panel="kn_s0">
            <div class="group kn-group">
              <div class="group-title">Раздел 0</div>
              <div class="kn-form-grid">
                <div class="kn-field span-6"><label for="kn_station">Позывной станции</label><input id="kn_station" class="kn-input" type="text" value="Kasmeteo_KM"></div>
                <div class="kn-field"><label for="kn_day">День</label><input id="kn_day" class="kn-input" type="text" readonly></div>
                <div class="kn-field"><label for="kn_time">Срок</label><input id="kn_time" class="kn-input" type="text" readonly></div>
                <div class="kn-field"><label for="kn_lat">Широта</label><input id="kn_lat" class="kn-input" type="text" readonly></div>
                <div class="kn-field"><label for="kn_lon">Долгота</label><input id="kn_lon" class="kn-input" type="text" readonly></div>
                <div class="kn-field"><label for="kn_quadrant">Квадрант</label><select id="kn_quadrant" class="kn-select"></select></div>
              </div>
            </div>
          </div>

          <div class="kn-panel" data-kn-panel="kn_s1">
            <div class="group kn-group">
              <div class="group-title">Основные параметры</div>
              <div class="kn-form-grid">
                <div class="kn-field"><label for="kn_temp">Температура, °C</label><input id="kn_temp" class="kn-input" type="text"></div>
                <div class="kn-field"><label for="kn_humidity">Относительная влажность, %</label><input id="kn_humidity" class="kn-input" type="text"></div>
                <div class="kn-field"><label for="kn_precip">Интенсивность осадков, мм/ч</label><input id="kn_precip" class="kn-input" type="text"></div>
                <div class="kn-field"><label for="kn_wind_dir">Направление ветра</label><select id="kn_wind_dir" class="kn-select"></select></div>
                <div class="kn-field"><label for="kn_wind_speed">Скорость ветра, м/с</label><input id="kn_wind_speed" class="kn-input" type="text"></div>
                <div class="kn-field"><label for="kn_visibility">Видимость</label><select id="kn_visibility" class="kn-select"></select></div>
                <div class="kn-field"><label for="kn_pressure">Давление, гПа</label><input id="kn_pressure" class="kn-input" type="text"></div>
                <div class="kn-field"><label for="kn_baro_trend">Величина барич. тенд., гПа</label><input id="kn_baro_trend" class="kn-input" type="text"></div>
                <div class="kn-field span-6"><label for="kn_baro_char">Характеристика барич. тенд.</label><select id="kn_baro_char" class="kn-select"></select></div>
              </div>
            </div>

            <div class="group kn-group">
              <div class="group-title">Параметры облачности</div>
              <div class="kn-form-grid">
                <div class="kn-field span-6"><label for="kn_cloud_cover">Общий балл облачности</label><select id="kn_cloud_cover" class="kn-select"></select></div>
                <div class="kn-field span-6"><label for="kn_cloud_amount">Количество облаков CL/CM</label><select id="kn_cloud_amount" class="kn-select"></select></div>
                <div class="kn-field span-6"><label for="kn_cloud_cl">Облака CL</label><select id="kn_cloud_cl" class="kn-select"></select></div>
                <div class="kn-field span-6"><label for="kn_cloud_cm">Облака CM</label><select id="kn_cloud_cm" class="kn-select"></select></div>
                <div class="kn-field span-6"><label for="kn_cloud_ch">Облака CH</label><select id="kn_cloud_ch" class="kn-select"></select></div>
                <div class="kn-field span-6"><label for="kn_cloud_height">Высота облаков CL/CM</label><select id="kn_cloud_height" class="kn-select"></select></div>
              </div>
            </div>

            <div class="group kn-group">
              <div class="group-title">Дополнительные параметры погоды</div>
              <div class="kn-form-grid">
                <div class="kn-field span-4"><label for="kn_weather_indicator">Указатель</label><select id="kn_weather_indicator" class="kn-select"></select></div>
                <div class="kn-field span-8"><label for="kn_weather_at_time">Погода в срок</label><select id="kn_weather_at_time" class="kn-select" disabled></select></div>
                <div class="kn-field span-6"><label for="kn_weather_w1">Погода между сроками (W1)</label><select id="kn_weather_w1" class="kn-select" disabled></select></div>
                <div class="kn-field span-6"><label for="kn_weather_w2">Погода между сроками (W2)</label><select id="kn_weather_w2" class="kn-select" disabled></select></div>
              </div>
            </div>
          </div>

          <div class="kn-panel" data-kn-panel="kn_s2">
            <div class="group kn-group">
              <div class="group-title">Параметры судна и волн</div>
              <div class="kn-form-grid">
                <div class="kn-field"><label for="kn_ship_direction">Ген. направление судна</label><select id="kn_ship_direction" class="kn-select"></select></div>
                <div class="kn-field"><label for="kn_ship_speed">Средняя скорость судна</label><select id="kn_ship_speed" class="kn-select"></select></div>
                <div class="kn-field"><label for="kn_wave_period">Период волн, с</label><input id="kn_wave_period" class="kn-input" type="text"></div>
                <div class="kn-field"><label for="kn_wave_height">Высота волн, м</label><input id="kn_wave_height" class="kn-input" type="text"></div>
                <div class="kn-field"><label for="kn_water_surface_temp">Температура поверхности слоя воды, °C</label><input id="kn_water_surface_temp" class="kn-input" type="text"></div>
                <div class="kn-field"><label for="kn_wind_wave_period">Период ветровых волн, с</label><input id="kn_wind_wave_period" class="kn-input" type="text"></div>
                <div class="kn-field"><label for="kn_wind_wave_height">Высота ветровых волн, м</label><input id="kn_wind_wave_height" class="kn-input" type="text"></div>
              </div>
            </div>

            <div class="group kn-group">
              <div class="group-title">Волны зыби</div>
              <div class="kn-form-grid">
                <div class="kn-field span-4"><label for="kn_wave_z1_direction">Направление волн зыби (1)</label><select id="kn_wave_z1_direction" class="kn-select"></select></div>
                <div class="kn-field"><label for="kn_wave_z1_period">Период волн зыби (1), с</label><input id="kn_wave_z1_period" class="kn-input" type="text"></div>
                <div class="kn-field"><label for="kn_wave_z1_height">Высота волн зыби (1), м</label><input id="kn_wave_z1_height" class="kn-input" type="text"></div>
                <div class="kn-field span-4"><label for="kn_wave_z2_direction">Направление волн зыби (2)</label><select id="kn_wave_z2_direction" class="kn-select"></select></div>
                <div class="kn-field"><label for="kn_wave_z2_period">Период волн зыби (2), с</label><input id="kn_wave_z2_period" class="kn-input" type="text"></div>
                <div class="kn-field"><label for="kn_wave_z2_height">Высота волн зыби (2), м</label><input id="kn_wave_z2_height" class="kn-input" type="text"></div>
              </div>
            </div>

            <div class="group kn-group">
              <div class="group-title">Определение судна</div>
              <div class="kn-form-grid">
                <div class="kn-field span-4"><label for="kn_cause_icing">Причина обледенения</label><select id="kn_cause_icing" class="kn-select"></select></div>
                <div class="kn-field span-4"><label for="kn_charact_icing">Характеристика обледенения</label><select id="kn_charact_icing" class="kn-select" disabled></select></div>
                <div class="kn-field span-4"><label for="kn_ice_thickness">Толщина отложения льда, см</label><input id="kn_ice_thickness" class="kn-input" type="text"></div>
              </div>
            </div>

            <div class="group kn-group">
              <div class="group-title">Морской лед</div>
              <div class="kn-form-grid">
                <div class="kn-field span-12"><label for="kn_cohesion">Сплоченность, распределение морского льда</label><select id="kn_cohesion" class="kn-select"></select></div>
                <div class="kn-field span-6"><label for="kn_age">Возраст</label><select id="kn_age" class="kn-select" disabled></select></div>
                <div class="kn-field span-6"><label for="kn_icebergs">Айсберги</label><select id="kn_icebergs" class="kn-select" disabled></select></div>
                <div class="kn-field span-6"><label for="kn_ice_edge">Пеленг кромки льда</label><select id="kn_ice_edge" class="kn-select" disabled></select></div>
                <div class="kn-field span-6"><label for="kn_ice_conditions">Текущие ледовые условия и их тенденция за 3 часа</label><select id="kn_ice_conditions" class="kn-select" disabled></select></div>
              </div>
            </div>
          </div>

          <div class="kn-panel" data-kn-panel="kn_code">
            <div class="group kn-group">
              <div class="group-title">Сгенерированный код</div>
              <textarea id="kn_output" class="kn-output" readonly></textarea>
              <div class="kn-output-actions">
                <button type="button" class="scene-btn" onclick="generateKnCode()">Обновить код</button>
                <button type="button" class="scene-btn" onclick="downloadKnCode()">Скачать TXT</button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </section>

  <section id="logs_tab" class="page">
    <div class="page-fit">
      <div class="group">
        <div class="group-title">Технические логи</div>
        <div class="logs-meta">Корневая директория логов: <span id="logsDirLabel" class="logs-path">—</span></div>
        <div class="logs-meta">Технические логи находятся в папке <span class="logs-path">logs/technical</span>. Открой её слева, чтобы увидеть файлы <span class="logs-path">technical_YYYY-MM-DD.log</span>.</div>

        <div class="logs-toolbar">
          <button onclick="loadLogs(currentLogsDir)">Обновить папку</button>
          <button onclick="openParentDir()">На уровень выше</button>
          <select id="downloadFormat">
            <option value="original">Оригинальный формат</option>
            <option value="txt">TXT</option>
          </select>
          <button onclick="downloadSelected()">Скачать выбранный файл</button>
          <button onclick="downloadSelectedAsTxt()">Скачать выбранный как TXT</button>
          <button onclick="downloadArchive()">Скачать всю директорию ZIP</button>
        </div>

        <div class="logs-meta">Текущая папка: <span id="currentLogsFolder" class="logs-path">logs</span></div>
        <div class="logs-meta">Выбранный файл: <span id="selectedLogFile" class="logs-path">не выбран</span></div>

        <div class="logs-breadcrumbs" id="logsBreadcrumbs"></div>

        <div class="logs-browser">
          <div class="logs-panel">
            <div class="logs-panel-title">Содержимое папки</div>
            <div id="logsFolders" class="logs-folders"></div>
            <div class="logs-table-wrap">
              <table class="logs-table">
                <thead>
                  <tr>
                    <th>Имя</th>
                    <th>Тип</th>
                    <th>Размер / элементов</th>
                    <th>Изменён</th>
                  </tr>
                </thead>
                <tbody id="logsTableBody"></tbody>
              </table>
            </div>
          </div>

          <div class="logs-panel">
            <div class="logs-preview-head">
              <div>
                <div class="logs-panel-title">Просмотр файла</div>
                <div class="logs-preview-meta" id="logPreviewMeta">Файл не выбран</div>
              </div>
              <button onclick="reloadSelectedLogPreview()" class="scene-btn" type="button">Обновить просмотр</button>
            </div>
            <div id="logPreviewWarning"></div>
            <pre id="logPreviewContent" class="logs-preview">Выберите файл в списке слева, чтобы посмотреть его содержимое.</pre>
          </div>
        </div>
      </div>
    </div>
  </section>


</div>

<div class="footer-nav">
  <div class="group">
    <div class="group-title">GPS / Навигация</div>
    <div class="nav-grid">
      <div class="nav-box"><div class="nav-label">Станция</div><div class="nav-value" id="gps_station_global">—</div></div>
      <div class="nav-box"><div class="nav-label">Широта</div><div class="nav-value" id="gps_lat_global">—</div></div>
      <div class="nav-box"><div class="nav-label">Долгота</div><div class="nav-value" id="gps_lon_global">—</div></div>
      <div class="nav-box"><div class="nav-label">Курс</div><div class="nav-value" id="gps_course_global">—</div></div>
      <div class="nav-box"><div class="nav-label">Скорость</div><div class="nav-value" id="gps_speed_global">—</div></div>
      <div class="nav-box"><div class="nav-label">Дата</div><div class="nav-value" id="gps_date_global">—</div></div>
      <div class="nav-box"><div class="nav-label">Время</div><div class="nav-value" id="gps_time_global">—</div></div>
      <div class="nav-box"><div class="nav-label">Статус</div><div class="nav-value" id="gps_status_global"><span class="status-indicator status-indicator-green" title="Все датчики: данные есть" aria-label="Все датчики: данные есть"><span class="status-dot" aria-hidden="true"></span></span></div></div>
    </div>
  </div>
</div>

<script>
const PRESSURE_TREND_LIMIT = __PRESSURE_TREND_LIMIT__;
let selectedLogPath = null;
let currentLogsDir = "";
let currentLogsParentDir = null;
const buoyWaveHistory = [];
const BUOY_HISTORY_LIMIT = 30;
const supportsZoom = typeof CSS !== "undefined" && CSS.supports && CSS.supports("zoom", "1");

function stringifyForTechnicalLog(value){
  if(value instanceof Error){
    return value.stack || value.message || String(value);
  }
  if(typeof value === 'object' && value !== null){
    try { return JSON.stringify(value); } catch(_err) { return String(value); }
  }
  return String(value);
}

const originalConsoleMethods = {};
if(typeof console !== 'undefined'){
  ['log', 'info', 'warn', 'error', 'debug'].forEach(method => {
    originalConsoleMethods[method] = typeof console[method] === 'function' ? console[method].bind(console) : null;
  });
}

function sendTechnicalClientLog(level, source, args){
  try{
    const message = Array.from(args || []).map(stringifyForTechnicalLog).join(' ');
    if(!message.trim()) return;
    fetch('/api/client-log', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ level, source, message }),
      keepalive: true
    }).catch(() => {});
  }catch(_err){}
}

function technicalLog(level, ...args){
  const consoleMethod = level === 'error' ? 'error' : (level === 'warning' ? 'warn' : level);
  const original = originalConsoleMethods[consoleMethod] || originalConsoleMethods.log;
  if(original) original(...args);
  sendTechnicalClientLog(level || 'info', 'browser', args);
}

function installConsoleLogBridge(){
  if(typeof console === 'undefined') return;
  if(window.__technicalConsoleBridgeInstalled) return;
  window.__technicalConsoleBridgeInstalled = true;
  const levelMap = {log: 'info', info: 'info', warn: 'warning', error: 'error', debug: 'debug'};
  Object.keys(levelMap).forEach(method => {
    const original = originalConsoleMethods[method];
    if(!original) return;
    console[method] = function(...args){
      original(...args);
      sendTechnicalClientLog(levelMap[method], 'browser-console', args);
    };
  });
}

installConsoleLogBridge();

function isNoData(value){
  if(value === null || value === undefined) return true;

  if(typeof value === 'string'){
    const v = value.trim().toLowerCase();
    return (
      v === '' ||
      v === '—' ||
      v === '-' ||
      v === 'no data' ||
      v === 'wait' ||
      v === 'нет данных' ||
      v === 'н.д' ||
      v === 'error' ||
      v === 'ошибка' ||
      v === 'nan' ||
      v === 'undefined' ||
      v === 'null'
    );
  }

  if(typeof value === 'number' && !Number.isFinite(value)) return true;

  return false;
}

function setText(id, value){
  const el = document.getElementById(id);
  if(!el) return;
  el.textContent = value ?? '—';
}

function normalizeStatusLevel(level){
  const value = String(level || 'green').toLowerCase();
  if(value === 'red' || value === 'error' || value === 'bad') return 'red';
  if(value === 'yellow' || value === 'warning' || value === 'warn') return 'yellow';
  return 'green';
}

function setStatusIndicator(id, level, label){
  const el = document.getElementById(id);
  if(!el) return;
  const normalized = normalizeStatusLevel(level);
  const title = label || (normalized === 'green' ? 'Все датчики: данные есть' : normalized === 'yellow' ? 'Есть предупреждения по датчикам' : 'Есть ошибки по датчикам');
  el.className = `status-indicator status-indicator-${normalized}`;
  el.title = title;
  el.setAttribute('aria-label', title);
  el.innerHTML = '<span class="status-dot" aria-hidden="true"></span>';
}

function getSystemStatusIndicator(data){
  const indicator = data && data.status_indicator ? data.status_indicator : {};
  return {
    level: indicator.level || 'green',
    label: indicator.label || 'Все датчики: данные есть'
  };
}

function toNum(v, fallback=0){
  if(isNoData(v)) return fallback;
  const n = Number(v);
  return Number.isFinite(n) ? n : fallback;
}

function formatValue(value, unit = '', digits = null){
  if(isNoData(value)) return 'Н.Д';

  const n = Number(value);
  if(Number.isFinite(n)){
    const out = digits === null ? String(n) : n.toFixed(digits);
    return unit ? `${out} ${unit}` : out;
  }

  return unit ? `${value} ${unit}` : String(value);
}

function getPressureTrendValue(data){
  const main = data && data.main ? data.main : {};
  if(!isNoData(main.pressure_trend)) return main.pressure_trend;
  return main.pressure_trend_hpa_3h;
}

function getPressureTrendSource(data){
  const main = data && data.main ? data.main : {};
  if(!isNoData(main.pressure_trend)) return 'data.main.pressure_trend';
  return 'data.main.pressure_trend_hpa_3h';
}

function logPressureTrendAndWindRosePayload(data, payload){
  try{
    const main = data && data.main ? data.main : {};
    const wind = data && data.wind ? data.wind : {};
    const chartValues = (main && main.pressure_trend_history) || (wind && wind.pressure_trend_history) || [];
    const chartSource = (main && main.pressure_trend_history) ? 'data.main.pressure_trend_history' : 'data.wind.pressure_trend_history';

    technicalLog('error', 'ERROR pressure_trend_frontend_payload', {
      where: 'lan_web.web.templates.refreshData',
      value_element_ids: ['main_pressure_trend', 'main_pressure_trend_big'],
      value_source: getPressureTrendSource(data),
      value_passed_to_text: getPressureTrendValue(data),
      raw_main_pressure_trend: main.pressure_trend,
      raw_main_pressure_trend_hpa_3h: main.pressure_trend_hpa_3h,
      graph_svg_id: 'pressureTrendSvgMain',
      graph_source: chartSource,
      graph_values_passed_to_drawLineChart: chartValues,
      graph_values_count: Array.isArray(chartValues) ? chartValues.length : 0
    });

    technicalLog('error', 'ERROR wind_rose_frontend_payload', {
      where: 'lan_web.web.templates.refreshData',
      selected_side: wind.selected_side || (main && main.selected_board),
      roses_passed_to_drawWindDiagram: {
        windSvgApparentMain: {
          from: 'data.wind.selected_apparent || data.wind.apparent',
          speed: payload.mainWindApp && payload.mainWindApp.speed,
          direction: payload.mainWindApp && payload.mainWindApp.direction,
          ship_angle: payload.mainWindApp && payload.mainWindApp.ship_angle,
          instant_direction: payload.mainWindApp && payload.mainWindApp.direction,
          sector_10min_external_light_blue: payload.mainApp && (payload.mainApp.sector_10min || payload.mainApp.sector),
          sector_2min_internal_gray: payload.mainApp && payload.mainApp.sector_2min
        },
        windSvgTrueMain: {
          from: 'data.wind.calculated_true || data.wind.true',
          speed: payload.mainWindTrue && payload.mainWindTrue.speed,
          direction: payload.mainWindTrue && payload.mainWindTrue.direction,
          ship_angle: payload.mainWindTrue && payload.mainWindTrue.ship_angle,
          instant_direction: payload.mainWindTrue && payload.mainWindTrue.direction,
          sector_10min_external_light_blue: payload.mainTrue && (payload.mainTrue.sector_10min || payload.mainTrue.sector),
          sector_2min_internal_gray: payload.mainTrue && payload.mainTrue.sector_2min
        },
        windSvgSensor1: {
          from: 'data.wind.boards.left',
          speed: payload.sensor1 && payload.sensor1.speed,
          direction: payload.sensor1 && payload.sensor1.direction,
          ship_angle: payload.sensor1 && payload.sensor1.ship_angle,
          instant_direction: payload.sensor1 && payload.sensor1.direction,
          sector_10min_external_light_blue: payload.boardLeftData && (payload.boardLeftData.sector_10min || payload.boardLeftData.sector),
          sector_2min_internal_gray: payload.boardLeftData && payload.boardLeftData.sector_2min
        },
        windSvgSensor2: {
          from: 'data.wind.boards.right',
          speed: payload.sensor2 && payload.sensor2.speed,
          direction: payload.sensor2 && payload.sensor2.direction,
          ship_angle: payload.sensor2 && payload.sensor2.ship_angle,
          instant_direction: payload.sensor2 && payload.sensor2.direction,
          sector_10min_external_light_blue: payload.boardRightData && (payload.boardRightData.sector_10min || payload.boardRightData.sector),
          sector_2min_internal_gray: payload.boardRightData && payload.boardRightData.sector_2min
        }
      },
      raw_wind_payload_from_api: {
        apparent: wind.apparent,
        selected_apparent: wind.selected_apparent,
        true: wind.true,
        calculated_true: wind.calculated_true,
        boards: wind.boards,
        direction_history_10min: wind.direction_history,
        direction_history_2min: wind.direction_history_2min
      }
    });
  }catch(err){
    technicalLog('error', 'ERROR debug_payload_logging_error', err);
  }
}

function formatBoardSide(side){
  const value = String(side || '').trim().toUpperCase();
  if(value === 'L' || value === 'LEFT' || value === 'Л' || value === 'ЛБ') return 'Левый борт';
  if(value === 'R' || value === 'RIGHT' || value === 'П' || value === 'ПБ') return 'Правый борт';
  return 'Н.Д';
}

function fitPageContent(page){
  if(!page) return;
  const fit = page.querySelector('.page-fit');
  if(!fit) return;

  const resetFit = () => {
    fit.classList.remove('no-scale');
    fit.style.zoom = 1;
    fit.style.transform = 'none';
    fit.style.transformOrigin = 'top center';
    fit.style.width = '100%';
    fit.style.minHeight = 'auto';
    fit.style.marginLeft = 'auto';
    fit.style.marginRight = 'auto';
  };

  resetFit();

  if(page.dataset && page.dataset.noFit === '1'){
    fit.classList.add('no-scale');
    return;
  }

  if(page.dataset && page.dataset.fillScreen === '1'){
    fit.classList.add('no-scale');
    fit.style.width = '100%';
    fit.style.height = '100%';
    fit.style.minHeight = '0';
    return;
  }

  const content = document.querySelector('.content');
  const pageStyle = window.getComputedStyle(page);
  const contentStyle = content ? window.getComputedStyle(content) : null;
  const pagePaddingX = parseFloat(pageStyle.paddingLeft || 0) + parseFloat(pageStyle.paddingRight || 0);
  const pagePaddingY = parseFloat(pageStyle.paddingTop || 0) + parseFloat(pageStyle.paddingBottom || 0);
  const contentPaddingY = contentStyle
    ? parseFloat(contentStyle.paddingTop || 0) + parseFloat(contentStyle.paddingBottom || 0)
    : 0;

  const availableWidth = Math.max(1, page.clientWidth - pagePaddingX);
  const availableHeight = Math.max(1, (content ? content.clientHeight : page.clientHeight) - pagePaddingY - contentPaddingY);
  const aspect = availableWidth / Math.max(availableHeight, 1);

  // Базовая ширина больше не фиксирована на 1920px.
  // На широких экранах берём компактную виртуальную панель и увеличиваем её,
  // а на 5:4 / 4:3 используем более узкую базу, чтобы не получать мелкий масштаб.
  let designWidth = 1580;
  if(aspect < 1.35){
    designWidth = 1160;
  }else if(aspect < 1.62){
    designWidth = 1340;
  }

  const MAX_UPSCALE = 1.55;
  const MIN_SCALE = 0.72;

  fit.style.width = `${designWidth}px`;
  fit.style.minHeight = 'auto';

  // Замеряем естественный размер после выбора базовой ширины.
  const naturalWidth = Math.max(designWidth, fit.scrollWidth || 0);
  const naturalHeight = Math.max(1, fit.scrollHeight || fit.getBoundingClientRect().height || 0);

  let scale = Math.min(availableWidth / naturalWidth, availableHeight / naturalHeight, MAX_UPSCALE);
  if(!Number.isFinite(scale) || scale <= 0) scale = 1;
  scale = Math.max(MIN_SCALE, Math.min(MAX_UPSCALE, scale));

  // Если панель почти помещается, лучше оставить нормальный крупный размер,
  // чем сжимать весь интерфейс из-за нескольких пикселей.
  if(scale > 0.96 && scale < 1){
    scale = 1;
  }

  if(supportsZoom){
    fit.style.zoom = scale;
    fit.style.transform = 'none';
  }else{
    fit.style.zoom = 1;
    fit.style.transform = `scale(${scale})`;
  }
}

function fitActivePage(){
  fitPageContent(document.querySelector('.page.active'));
}

function switchTab(tabId){
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.classList.toggle('active', btn.dataset.tab === tabId);
  });
  document.querySelectorAll('.page').forEach(page => {
    page.classList.toggle('active', page.id === tabId);
  });
  const footerNav = document.querySelector('.footer-nav');
  if(footerNav) footerNav.classList.toggle('hidden', tabId === 'kn01_tab');
  if(tabId === 'logs_tab') loadLogs();
  if(tabId === 'camera_tab') {
    setTimeout(() => { updateCameraStats(); updateCameraLogs(); fitActivePage(); }, 100);
  } else {
    requestAnimationFrame(() => fitPageContent(document.getElementById(tabId)));
  }
}

document.querySelectorAll('.tab-btn').forEach(btn => {
  btn.addEventListener('click', () => switchTab(btn.dataset.tab));
});

function polarPoint(angleDeg, radius){
  const rad = angleDeg * Math.PI / 180.0;
  return [Math.sin(rad) * radius, -Math.cos(rad) * radius];
}

function textBox(x, y, text, opts={}){
  const fontSize = opts.fontSize || 12;
  const paddingX = opts.paddingX || 6;
  const paddingY = opts.paddingY || 4;
  const fill = opts.fill || '#fff';
  const textColor = opts.textColor || '#444';
  const stroke = opts.stroke || '#d8dde4';
  const width = Math.max(22, text.length * fontSize * 0.58 + paddingX * 2);
  const height = fontSize + paddingY * 2 + 2;
  return `
    <rect x="${x - width/2}" y="${y - height/2}" rx="7" ry="7" width="${width}" height="${height}" fill="${fill}" stroke="${stroke}"/>
    <text x="${x}" y="${y + fontSize*0.33 - 1}" font-size="${fontSize}" font-weight="600" fill="${textColor}" text-anchor="middle">${text}</text>
  `;
}

function sectorPath(minAngle, maxAngle, rMin, rMax){
  function angleArray(a1, a2, steps){
    const arr = [];
    if(a1 <= a2){
      for(let i=0;i<=steps;i++) arr.push(a1 + (a2-a1)*i/steps);
    } else {
      for(let i=0;i<=steps;i++) arr.push(a1 + (360-a1+a2)*i/steps);
    }
    return arr.map(a => a % 360);
  }
  const outerAngles = angleArray(minAngle, maxAngle, 50);
  const innerAngles = [...outerAngles].reverse();
  let d = '';
  outerAngles.forEach((a, idx) => {
    const [x, y] = polarPoint(a, rMax);
    d += (idx === 0 ? `M ${x} ${y}` : ` L ${x} ${y}`);
  });
  innerAngles.forEach(a => {
    const [x, y] = polarPoint(a, rMin);
    d += ` L ${x} ${y}`;
  });
  d += ' Z';
  return d;
}


function normalizeWindSector(sector, fallbackDirection){
  if(!sector || isNoData(sector.left) || isNoData(sector.right)) return null;
  const left = ((toNum(sector.left) % 360) + 360) % 360;
  const right = ((toNum(sector.right) % 360) + 360) % 360;
  const meanSource = !isNoData(sector.mean) ? sector.mean : fallbackDirection;
  let mean = ((toNum(meanSource) % 360) + 360) % 360;
  const width = !isNoData(sector.width) ? toNum(sector.width) : windSectorSpan(left, right);

  // Защита от случая перехода через 0°: отметка среднего должна лежать
  // внутри той же дуги left -> right, по которой закрашен сектор. Если
  // пришедшее среднее оказалось на противоположной стороне розы, переносим
  // его в середину закрашенной дуги, чтобы черта не рисовалась вне сектора.
  if(!angleInsideSectorArc(mean, left, right)){
    mean = sectorArcMidpoint(left, right);
  }

  return {left, right, mean, width};
}

function windSectorSpan(left, right){
  return (right - left + 360) % 360;
}

function angleInsideSectorArc(angle, left, right){
  const span = windSectorSpan(left, right);
  if(span >= 359.5) return true;
  const rel = (angle - left + 360) % 360;
  return rel <= span + 0.001;
}

function sectorArcMidpoint(left, right){
  return (left + windSectorSpan(left, right) / 2) % 360;
}

function sectorPathFromStats(sector, rMin, rMax){
  let left = sector.left;
  let right = sector.right;
  const span = windSectorSpan(left, right);
  if(span < 0.5){
    left = (sector.mean - 2 + 360) % 360;
    right = (sector.mean + 2) % 360;
  }
  return sectorPath(left, right, rMin, rMax);
}

function sectorEdgeLine(angle, rMin, rMax, stroke, strokeWidth, dashArray){
  const start = polarPoint(angle, rMin);
  const end = polarPoint(angle, rMax);
  const dash = dashArray ? ` stroke-dasharray="${dashArray}"` : '';
  return `<line x1="${start[0]}" y1="${start[1]}" x2="${end[0]}" y2="${end[1]}" stroke="${stroke}" stroke-width="${strokeWidth}"${dash}/>`;
}

function sectorMeanTick(angle, rMin, rMax, stroke, strokeWidth){
  if(isNoData(angle)) return '';
  const a = ((toNum(angle) % 360) + 360) % 360;
  const ringWidth = Math.max(1, rMax - rMin);
  // Небольшая черта среднего значения рисуется внутри своего кольца,
  // а не как луч от центра. Так она не залезает в белую центральную часть.
  const tickHalf = Math.min(7, ringWidth * 0.34);
  const rMid = (rMin + rMax) / 2;
  const start = polarPoint(a, rMid - tickHalf);
  const end = polarPoint(a, rMid + tickHalf);
  return `<line x1="${start[0]}" y1="${start[1]}" x2="${end[0]}" y2="${end[1]}" stroke="${stroke}" stroke-width="${strokeWidth}" stroke-linecap="round"/>`;
}

function drawWindDiagram(svgId, speed, direction, shipAngle, sector10min=null, sector2min=null){
  const svg = document.getElementById(svgId);
  if(!svg) return;

  const dir = ((toNum(direction) % 360) + 360) % 360;
  const ship = shipAngle == null ? null : (((toNum(shipAngle) % 360) + 360) % 360);
  const sector10Stats = normalizeWindSector(sector10min, dir);
  const sector2Stats = normalizeWindSector(sector2min, dir);

  const gridInnerRadius = 30;
  const gridStep = 18;
  const gridOuterRadius = 120;
  const protectedWhiteRadius = 74;

  // Сетка остаётся прежнего размера. Сдвигаем только сектора:
  // серый сектор начинается сразу за белой центральной зоной,
  // светло-синий сектор занимает внешнее кольцо внутри старой окружности сетки.
  const sectorGap = 2;
  const sector2InnerRadius = protectedWhiteRadius + sectorGap;
  const sector2OuterRadius = 96;
  const sector10InnerRadius = 99;
  const sector10OuterRadius = gridOuterRadius - sectorGap;

  let html = '<rect x="-168" y="-168" width="336" height="336" rx="12" fill="#ffffff"/>';

  // Сектора рисуются ДО сетки и ДО белой центральной окружности.
  // Поэтому они находятся только в старой рабочей зоне розы и не заходят в белый центр.
  if(sector10Stats){
    const sectorOuter = sectorPathFromStats(sector10Stats, sector10InnerRadius, sector10OuterRadius);
    html += `<path d="${sectorOuter}" fill="rgba(83, 153, 245, 0.28)" stroke="#9bbff0" stroke-width="1.1"/>`;
  }

  if(sector2Stats){
    const sectorInner = sectorPathFromStats(sector2Stats, sector2InnerRadius, sector2OuterRadius);
    html += `<path d="${sectorInner}" fill="rgba(132, 140, 152, 0.34)" stroke="#8e98a6" stroke-width="1.0"/>`;
  }

  // Старая сетка: радиусы и внешний контур не меняем.
  for(let r=gridInnerRadius; r<=gridOuterRadius; r+=gridStep){
    html += `<circle cx="0" cy="0" r="${r}" fill="none" stroke="#c0c7d0" stroke-width="1"/>`;
  }

  for(let a=0; a<360; a+=10){
    const p = polarPoint(a, gridOuterRadius);
    html += `<line x1="0" y1="0" x2="${p[0]}" y2="${p[1]}" stroke="#c8cfd8" stroke-width="${a % 30 === 0 ? 1.4 : 1}"/>`;
    if(a % 30 === 0){
      const t = polarPoint(a, 137);
      html += textBox(t[0], t[1], String(a), {fontSize:15, paddingX:7, paddingY:4, fill:'#ffffff', textColor:'#5e6671', stroke:'#d3dae3'});
    }
  }

  if(sector10Stats){
    html += sectorEdgeLine(sector10Stats.left, sector10InnerRadius, sector10OuterRadius, '#7c97d6', 1.2, '4 3');
    html += sectorEdgeLine(sector10Stats.right, sector10InnerRadius, sector10OuterRadius, '#7c97d6', 1.2, '4 3');
    // Черта среднего направления за 10 минут — во внешнем светло-синем секторе.
    html += sectorMeanTick(sector10Stats.mean, sector10InnerRadius, sector10OuterRadius, '#0e4fb5', 4.2);
  }
  if(sector2Stats){
    html += sectorEdgeLine(sector2Stats.left, sector2InnerRadius, sector2OuterRadius, '#7b8490', 1, '3 3');
    html += sectorEdgeLine(sector2Stats.right, sector2InnerRadius, sector2OuterRadius, '#7b8490', 1, '3 3');
    // Черта среднего направления за 2 минуты — во внутреннем сером секторе.
    html += sectorMeanTick(sector2Stats.mean, sector2InnerRadius, sector2OuterRadius, '#4e5662', 3.8);
  }

  // Белая центральная окружность — ограждение, которое отделяет центр розы от секторов.
  html += `<circle cx="0" cy="0" r="${protectedWhiteRadius}" fill="#ffffff" stroke="#99a5b3" stroke-width="1.7"/>`;

  if(ship !== null){
    const pts = [[0,-62],[-9,9],[-6,62],[6,62],[9,9],[0,-62]];
    const rad = (-ship + 90) * Math.PI / 180.0;
    const rot = pts.map(([x, y]) => [x * Math.cos(rad) - y * Math.sin(rad), x * Math.sin(rad) + y * Math.cos(rad)]);
    const path = rot.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p[0]} ${p[1]}`).join(' ');
    html += `<path d="${path}" fill="rgba(255,255,255,0.94)" stroke="#111" stroke-width="1.6"/>`;
  }

  // Центральная тёмно-синяя линия: только мгновенное направление ветра.
  const displayDir = dir;
  const windEnd = polarPoint(displayDir, 112);
  html += `<line x1="0" y1="0" x2="${windEnd[0]}" y2="${windEnd[1]}" stroke="#173f91" stroke-width="3.6" stroke-linecap="round"/>`;

  html += textBox(0, -8, `${Math.round(displayDir)}°`, {fontSize:20, paddingX:11, paddingY:6, fill:'#ffffff', textColor:'#111', stroke:'#cfd6df'});
  html += textBox(0, 24, `${toNum(speed).toFixed(1)} м/с`, {fontSize:17, paddingX:11, paddingY:6, fill:'#ffffff', textColor:'#111', stroke:'#cfd6df'});

  svg.innerHTML = html;
}

const wind3DState = {
  yaw: -32,
  pitch: 22,
  zoom: 1.0,
  dragging: false,
  pointerId: null,
  lastX: 0,
  lastY: 0,
  initialized: false,
  lastPayload: null,
};

function setSceneInfo(){
  setText('sceneYaw', `${Math.round(wind3DState.yaw)}°`);
  setText('scenePitch', `${Math.round(wind3DState.pitch)}°`);
  setText('sceneZoom', `${wind3DState.zoom.toFixed(2)}x`);
}

function clamp(value, min, max){
  return Math.min(max, Math.max(min, value));
}

function rotateWorldPoint(x, y, z){
  const yaw = wind3DState.yaw * Math.PI / 180.0;
  const pitch = wind3DState.pitch * Math.PI / 180.0;

  const x1 = x * Math.cos(yaw) - y * Math.sin(yaw);
  const y1 = x * Math.sin(yaw) + y * Math.cos(yaw);
  const z1 = z;

  const y2 = y1 * Math.cos(pitch) - z1 * Math.sin(pitch);
  const z2 = y1 * Math.sin(pitch) + z1 * Math.cos(pitch);

  return {x:x1, y:y2, depth:z2};
}

function project3DState(x, y, z){
  const p = rotateWorldPoint(x, y, z);
  const perspective = clamp(1 + p.depth * 0.09, 0.45, 2.2);
  const scale = 72 * wind3DState.zoom / perspective;
  return {
    x: 320 + p.x * scale,
    y: 190 - p.y * scale,
    depth: p.depth
  };
}

function makeArrowSegments(p1, p2, color, width){
  const angle = Math.atan2(p2.y - p1.y, p2.x - p1.x);
  const size = 12;
  const a1 = angle - Math.PI / 7;
  const a2 = angle + Math.PI / 7;
  const l1 = {x:p2.x - Math.cos(a1) * size, y:p2.y - Math.sin(a1) * size};
  const l2 = {x:p2.x - Math.cos(a2) * size, y:p2.y - Math.sin(a2) * size};
  return `
    <line x1="${p1.x}" y1="${p1.y}" x2="${p2.x}" y2="${p2.y}" stroke="${color}" stroke-width="${width}" stroke-linecap="round"/>
    <line x1="${p2.x}" y1="${p2.y}" x2="${l1.x}" y2="${l1.y}" stroke="${color}" stroke-width="${width}" stroke-linecap="round"/>
    <line x1="${p2.x}" y1="${p2.y}" x2="${l2.x}" y2="${l2.y}" stroke="${color}" stroke-width="${width}" stroke-linecap="round"/>
  `;
}

function arrowWithLabel(p1, p2, color, label, opts={}){
  const boxOffsetX = opts.boxOffsetX ?? 0;
  const boxOffsetY = opts.boxOffsetY ?? -18;
  const fontSize = opts.fontSize ?? 12;
  const width = opts.width ?? 4;
  return `
    ${makeArrowSegments(p1, p2, color, width)}
    ${textBox(p2.x + boxOffsetX, p2.y + boxOffsetY, label, {fontSize, paddingX:6, paddingY:3, fill:'#fff', textColor:color, stroke:'#d8dde4'})}
  `;
}

function relativeWindToShip(direction, shipAngle){
  const rel = (((toNum(direction) - toNum(shipAngle)) % 360) + 360) % 360;
  const rad = rel * Math.PI / 180.0;
  return {rel, rad};
}

function buildWindVector(sensor, lenScale=0.22, minLen=1.1){
  const speed = toNum(sensor.speed);
  const shipAngle = toNum(sensor.ship_angle);
  const {rel, rad} = relativeWindToShip(sensor.direction, shipAngle);
  const len = Math.max(minLen, speed * lenScale);
  return {
    rel,
    x: Math.cos(rad) * len,
    y: Math.sin(rad) * len,
    speed
  };
}

function buildBoard3DVectors(sensor1, sensor2, vector){
  const left = buildWindVector(sensor1, 0.23, 1.25);
  const right = buildWindVector(sensor2, 0.23, 1.25);
  const baseLift = clamp(toNum(vector && vector.z) * 0.08, -0.35, 0.8);
  const speedDeltaLift = clamp((toNum(sensor2 && sensor2.speed) - toNum(sensor1 && sensor1.speed)) * 0.06, -0.28, 0.28);
  const leftLift = clamp(baseLift - speedDeltaLift, -0.55, 1.0);
  const rightLift = clamp(baseLift + speedDeltaLift, -0.55, 1.0);
  return {
    left: {
      x: left.x,
      y: left.y,
      z: leftLift,
      module: Math.hypot(left.x, left.y, leftLift)
    },
    right: {
      x: right.x,
      y: right.y,
      z: rightLift,
      module: Math.hypot(right.x, right.y, rightLift)
    }
  };
}

function deckPoint(x, y){
  return project3DState(x, y, 0);
}

function drawDeckGrid(){
  const lines = [];
  for(let i=-4;i<=4;i+=1){
    const a = project3DState(-5, i, 0);
    const b = project3DState(5, i, 0);
    lines.push(`<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="#e4e9ef" stroke-width="1"/>`);
  }
  for(let i=-5;i<=5;i+=1){
    const a = project3DState(i, -4, 0);
    const b = project3DState(i, 4, 0);
    lines.push(`<line x1="${a.x}" y1="${a.y}" x2="${b.x}" y2="${b.y}" stroke="#eef2f6" stroke-width="1"/>`);
  }
  return lines.join('');
}

function drawShipHull(){
  const hull = [
    [3.9, 0, 0.02],
    [3.0, 1.18, 0.02],
    [-2.25, 1.18, 0.02],
    [-3.25, 0.56, 0.02],
    [-3.45, 0, 0.02],
    [-3.25, -0.56, 0.02],
    [-2.25, -1.18, 0.02],
    [3.0, -1.18, 0.02],
  ].map(([x,y,z]) => project3DState(x, y, z));

  const path = hull.map((p, idx) => `${idx === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ') + ' Z';

  const deckStrip1 = [
    [2.55, -0.34, 0.08], [-2.55, -0.34, 0.08], [-2.55, 0.34, 0.08], [2.55, 0.34, 0.08]
  ].map(([x,y,z]) => project3DState(x,y,z));
  const deckStripPath = deckStrip1.map((p, idx) => `${idx === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ') + ' Z';

  const bridge = [
    [1.0, -0.46, 0.12], [-0.2, -0.46, 0.12], [-0.2, 0.46, 0.12], [1.0, 0.46, 0.12]
  ].map(([x,y,z]) => project3DState(x,y,z));
  const bridgePath = bridge.map((p, idx) => `${idx === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ') + ' Z';

  const keelA = project3DState(-2.8, 0, 0.11);
  const keelB = project3DState(3.1, 0, 0.11);

  return `
    <path d="${path}" fill="rgba(233,239,246,0.72)" stroke="#bcc8d5" stroke-width="1.35"/>
    <path d="${deckStripPath}" fill="rgba(248,251,255,0.92)" stroke="#d4dde7" stroke-width="1.0"/>
    <path d="${bridgePath}" fill="rgba(241,246,252,0.96)" stroke="#c8d3df" stroke-width="1.0"/>
    <line x1="${keelA.x}" y1="${keelA.y}" x2="${keelB.x}" y2="${keelB.y}" stroke="#b7c4d2" stroke-width="1.1"/>
  `;
}

function drawAxis(origin, end, color, label, labelOffsetX=0, labelOffsetY=0){
  return `
    <line x1="${origin.x}" y1="${origin.y}" x2="${end.x}" y2="${end.y}" stroke="${color}" stroke-width="2.4"/>
    ${textBox(end.x + labelOffsetX, end.y + labelOffsetY, label, {fontSize:12, paddingX:5, paddingY:3, fill:'#fff', textColor:color, stroke:'#d8dde4'})}
  `;
}

function drawSceneLegend(){
  return `
    ${textBox(116, 28, 'Интерактивный 3D ветер по бортам', {fontSize:14, paddingX:8, paddingY:4, fill:'#fff'})}
    ${textBox(118, 56, 'X — нос / Y — правый борт / Z — вверх', {fontSize:12, paddingX:7, paddingY:4, fill:'#fff'})}
  `;
}

function draw3DWindScene(svgId, sensor1, sensor2, vector){
  const svg = document.getElementById(svgId);
  if(!svg) return;

  wind3DState.lastPayload = {sensor1, sensor2, vector};
  setSceneInfo();

  const base = project3DState(0, 0, 0);
  const axisX = project3DState(4.7, 0, 0);
  const axisY = project3DState(0, 4.2, 0);
  const axisZ = project3DState(0, 0, 3.4);

  const leftOriginWorld = {x:0.1, y:-1.45, z:0.16};
  const rightOriginWorld = {x:0.1, y:1.45, z:0.16};

  const boardVectors = buildBoard3DVectors(sensor1, sensor2, vector);
  const vLeft = boardVectors.left;
  const vRight = boardVectors.right;

  const leftStart = project3DState(leftOriginWorld.x, leftOriginWorld.y, leftOriginWorld.z);
  const rightStart = project3DState(rightOriginWorld.x, rightOriginWorld.y, rightOriginWorld.z);

  const leftLift = vLeft.z;
  const rightLift = vRight.z;

  const leftEndWorld = {
    x: leftOriginWorld.x + vLeft.x,
    y: leftOriginWorld.y + vLeft.y,
    z: leftOriginWorld.z + leftLift
  };
  const rightEndWorld = {
    x: rightOriginWorld.x + vRight.x,
    y: rightOriginWorld.y + vRight.y,
    z: rightOriginWorld.z + rightLift
  };

  const leftEnd = project3DState(leftEndWorld.x, leftEndWorld.y, leftEndWorld.z);
  const rightEnd = project3DState(rightEndWorld.x, rightEndWorld.y, rightEndWorld.z);
  const leftFoot = project3DState(leftEndWorld.x, leftEndWorld.y, 0);
  const rightFoot = project3DState(rightEndWorld.x, rightEndWorld.y, 0);

  const deckShadow = [
    project3DState(-5.0, -4.0, 0),
    project3DState(5.0, -4.0, 0),
    project3DState(5.0, 4.0, 0),
    project3DState(-5.0, 4.0, 0)
  ];
  const shadowPath = deckShadow.map((p, idx) => `${idx === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ') + ' Z';

  const leftPad = project3DState(leftOriginWorld.x, leftOriginWorld.y, 0.01);
  const rightPad = project3DState(rightOriginWorld.x, rightOriginWorld.y, 0.01);

  let html = `
    <rect x="0" y="0" width="640" height="360" fill="#f8fafc" rx="12"/>
    <path d="${shadowPath}" fill="rgba(245,248,252,0.92)" stroke="#d9e1ea" stroke-width="1.4"/>
    ${drawDeckGrid()}
    ${drawShipHull()}
    ${drawAxis(base, axisX, '#7d8995', 'X', 12, -2)}
    ${drawAxis(base, axisY, '#7d8995', 'Y', 12, 0)}
    ${drawAxis(base, axisZ, '#7d8995', 'Z', 0, -14)}
    ${drawSceneLegend()}
    ${textBox(leftPad.x - 6, leftPad.y + 18, 'Левый борт', {fontSize:12, paddingX:6, paddingY:3, fill:'#fff'})}
    ${textBox(rightPad.x + 12, rightPad.y + 18, 'Правый борт', {fontSize:12, paddingX:6, paddingY:3, fill:'#fff'})}
    <circle cx="${leftPad.x}" cy="${leftPad.y}" r="4.5" fill="#1f6feb" stroke="#fff" stroke-width="1.2"/>
    <circle cx="${rightPad.x}" cy="${rightPad.y}" r="4.5" fill="#1aa56b" stroke="#fff" stroke-width="1.2"/>
    <line x1="${leftFoot.x}" y1="${leftFoot.y}" x2="${leftEnd.x}" y2="${leftEnd.y}" stroke="#7ab2ff" stroke-dasharray="6 4" stroke-width="1.7"/>
    <line x1="${rightFoot.x}" y1="${rightFoot.y}" x2="${rightEnd.x}" y2="${rightEnd.y}" stroke="#7ddcb4" stroke-dasharray="6 4" stroke-width="1.7"/>
    <circle cx="${leftFoot.x}" cy="${leftFoot.y}" r="4.2" fill="#fff" stroke="#1f6feb" stroke-width="1.8"/>
    <circle cx="${rightFoot.x}" cy="${rightFoot.y}" r="4.2" fill="#fff" stroke="#1aa56b" stroke-width="1.8"/>
  `;

  html += arrowWithLabel(leftStart, leftEnd, '#1f6feb', `ЛБ ${toNum(sensor1.speed).toFixed(1)} м/с`, {boxOffsetX:0, boxOffsetY:-16, width:4.4});
  html += arrowWithLabel(rightStart, rightEnd, '#1aa56b', `ПБ ${toNum(sensor2.speed).toFixed(1)} м/с`, {boxOffsetX:0, boxOffsetY:-16, width:4.4});

  svg.innerHTML = html;
}

function redraw3DWindScene(){
  if(!wind3DState.lastPayload) return;
  draw3DWindScene('wind3dSvg', wind3DState.lastPayload.sensor1, wind3DState.lastPayload.sensor2, wind3DState.lastPayload.vector);
}

function applyScenePreset(mode){
  if(mode === 'top'){
    wind3DState.yaw = -90;
    wind3DState.pitch = 88;
    wind3DState.zoom = 0.95;
  }else if(mode === 'side'){
    wind3DState.yaw = -15;
    wind3DState.pitch = 12;
    wind3DState.zoom = 1.08;
  }else{
    wind3DState.yaw = -32;
    wind3DState.pitch = 22;
    wind3DState.zoom = 1.0;
  }
  redraw3DWindScene();
}

function init3DWindInteractions(){
  if(wind3DState.initialized) return;
  const svg = document.getElementById('wind3dSvg');
  if(!svg) return;

  const startDrag = (x, y) => {
    wind3DState.dragging = true;
    wind3DState.lastX = x;
    wind3DState.lastY = y;
    svg.classList.add('dragging');
  };

  const moveDrag = (x, y) => {
    if(!wind3DState.dragging) return;
    const dx = x - wind3DState.lastX;
    const dy = y - wind3DState.lastY;
    wind3DState.lastX = x;
    wind3DState.lastY = y;
    wind3DState.yaw = wind3DState.yaw + dx * 0.42;
    wind3DState.pitch = clamp(wind3DState.pitch - dy * 0.28, -80, 88);
    redraw3DWindScene();
  };

  const endDrag = () => {
    wind3DState.dragging = false;
    svg.classList.remove('dragging');
  };

  svg.addEventListener('mousedown', (evt) => {
    evt.preventDefault();
    startDrag(evt.clientX, evt.clientY);
  });
  window.addEventListener('mousemove', (evt) => moveDrag(evt.clientX, evt.clientY));
  window.addEventListener('mouseup', endDrag);
  svg.addEventListener('mouseleave', endDrag);

  svg.addEventListener('wheel', (evt) => {
    evt.preventDefault();
    const direction = evt.deltaY > 0 ? -0.08 : 0.08;
    wind3DState.zoom = clamp(wind3DState.zoom + direction, 0.55, 1.8);
    redraw3DWindScene();
  }, {passive:false});

  svg.addEventListener('touchstart', (evt) => {
    if(!evt.touches.length) return;
    const touch = evt.touches[0];
    startDrag(touch.clientX, touch.clientY);
  }, {passive:true});
  svg.addEventListener('touchmove', (evt) => {
    if(!evt.touches.length) return;
    const touch = evt.touches[0];
    moveDrag(touch.clientX, touch.clientY);
  }, {passive:true});
  svg.addEventListener('touchend', endDrag, {passive:true});

  document.querySelectorAll('[data-scene-action]').forEach(btn => {
    btn.addEventListener('click', () => applyScenePreset(btn.dataset.sceneAction));
  });

  wind3DState.initialized = true;
  setSceneInfo();
}

function drawLineChart(svgId, series, color){
  const svg = document.getElementById(svgId);
  if(!svg) return;

  const width = 600;
  const height = 210;
  const left = 55;
  const right = 12;
  const top = 15;
  const bottom = 25;
  const plotW = width - left - right;
  const plotH = height - top - bottom;
  const values = (series || []).map(Number).filter(v => !Number.isNaN(v));

  if(values.length === 0){ svg.innerHTML = ''; return; }

  let minV = Math.min(...values), maxV = Math.max(...values);
  if(minV === maxV){ minV -= 1; maxV += 1; }

  let html = '';
  for(let i=0;i<=5;i++){
    const y = top + i * (plotH / 5);
    const val = (maxV - (maxV - minV) * i / 5).toFixed(2);
    html += `<line x1="${left}" y1="${y}" x2="${width-right}" y2="${y}" stroke="#d0d7df" stroke-width="1"/>`;
    html += `<text x="${left - 8}" y="${y + 4}" font-size="11" fill="#666" text-anchor="end">${val}</text>`;
  }
  for(let i=0;i<PRESSURE_TREND_LIMIT;i++){
    const x = left + i * (plotW / Math.max(1, PRESSURE_TREND_LIMIT - 1));
    html += `<line x1="${x}" y1="${top}" x2="${x}" y2="${height-bottom}" stroke="#e7ebf0" stroke-width="1"/>`;
  }
  html += `<line x1="${left}" y1="${top}" x2="${left}" y2="${height-bottom}" stroke="#9aa4af" stroke-width="1.2"/>`;
  html += `<line x1="${left}" y1="${height-bottom}" x2="${width-right}" y2="${height-bottom}" stroke="#9aa4af" stroke-width="1.2"/>`;
  html += `<text x="16" y="${height/2}" font-size="12" fill="#555" transform="rotate(-90 16 ${height/2})">hPa/3ч</text>`;

  let path = '';
  values.forEach((v, i) => {
    const x = left + i * (plotW / Math.max(1, PRESSURE_TREND_LIMIT - 1));
    const y = top + (maxV - v) * plotH / (maxV - minV);
    path += (i === 0 ? `M ${x} ${y}` : ` L ${x} ${y}`);
  });
  html += `<path d="${path}" fill="none" stroke="${color}" stroke-width="2.5"/>`;
  svg.innerHTML = html;
}

function drawTemperatureProfile(svgId, points){
  const svg = document.getElementById(svgId);
  if(!svg) return;
  const width = 720;
  const height = 320;
  const left = 78;
  const right = 18;
  const top = 16;
  const bottom = 34;
  const plotW = width - left - right;
  const plotH = height - top - bottom;
  const series = (points || []).filter(p => p && Number.isFinite(p.depth) && Number.isFinite(p.temp));
  if(!series.length){ svg.innerHTML = ''; return; }
  let minTemp = Math.min(...series.map(p => p.temp));
  let maxTemp = Math.max(...series.map(p => p.temp));
  if(minTemp === maxTemp){ minTemp -= 1; maxTemp += 1; }
  const pad = Math.max(0.8, (maxTemp - minTemp) * 0.08);
  minTemp -= pad;
  maxTemp += pad;
  const depthMax = Math.max(...series.map(p => p.depth), 1000);
  let html = `<rect x="0" y="0" width="${width}" height="${height}" fill="#f8fafc" rx="12"/>`;

  for(let i=0;i<=5;i++){
    const y = top + i * (plotH / 5);
    const depth = Math.round(depthMax * i / 5);
    html += `<line x1="${left}" y1="${y}" x2="${width-right}" y2="${y}" stroke="#d9e0e8" stroke-width="1"/>`;
    html += `<text x="${left - 10}" y="${y + 4}" font-size="12" fill="#637080" text-anchor="end">${depth} м</text>`;
  }
  for(let i=0;i<=5;i++){
    const x = left + i * (plotW / 5);
    const temp = (minTemp + (maxTemp - minTemp) * i / 5).toFixed(1);
    html += `<line x1="${x}" y1="${top}" x2="${x}" y2="${height-bottom}" stroke="#ebf0f5" stroke-width="1"/>`;
    html += `<text x="${x}" y="${height - 10}" font-size="12" fill="#637080" text-anchor="middle">${temp}°C</text>`;
  }
  html += `<line x1="${left}" y1="${top}" x2="${left}" y2="${height-bottom}" stroke="#9aa4af" stroke-width="1.2"/>`;
  html += `<line x1="${left}" y1="${height-bottom}" x2="${width-right}" y2="${height-bottom}" stroke="#9aa4af" stroke-width="1.2"/>`;
  html += textBox(124, 24, 'Температура', {fontSize:13, paddingX:7, paddingY:4, fill:'#fff'});
  html += textBox(642, 24, 'Высота', {fontSize:13, paddingX:7, paddingY:4, fill:'#fff'});

  const coords = series.map(p => {
    const x = left + (p.temp - minTemp) * plotW / Math.max(0.001, maxTemp - minTemp);
    const y = top + p.depth * plotH / depthMax;
    return {...p, x, y};
  });
  const path = coords.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ');
  html += `<path d="${path}" fill="none" stroke="#c27c1a" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>`;
  coords.forEach(p => {
    html += `<circle cx="${p.x}" cy="${p.y}" r="4.5" fill="#c27c1a" stroke="#fff" stroke-width="1.5"/>`;
    html += textBox(p.x + 36, p.y - 12, `${p.temp.toFixed(1)}°`, {fontSize:12, paddingX:6, paddingY:3, fill:'#fff', textColor:'#6b4a0a', stroke:'#e2d0ab'});
  });
  svg.innerHTML = html;
}

function fillGps(gps){
  setText("gps_station_global", gps.station_name);
  setText("gps_lat_global", gps.lat);
  setText("gps_lon_global", gps.lon);
  setText("gps_course_global", formatValue(gps.course, '°', 1));
  setText("gps_speed_global", formatValue(gps.speed, 'уз', 1));
  setText("gps_date_global", gps.date);
  setText("gps_time_global", gps.time);
  setStatusIndicator("gps_status_global", "green", "Все датчики: данные есть");
}

const KN01_DATA = {"quadrants": ["СВ", "ЮВ", "ЮЗ", "СЗ"], "windDirections": ["Штиль", "ССВ", "СВ", "ВСВ", "В", "ВЮВ", "ЮВ", "ЮЮВ", "Ю", "ЮЮЗ", "ЮЗ", "ЗЮЗ", "СЗ", "ССЗ", "С", "Переменное"], "visibilities": ["Менее 50 м", "50 м", "200 м", "500 м", "1 км", "2 км", "4 км", "10 км", "20 км", "50 км и более", "Не определена"], "baroChars": ["Рост, затем падение", "Рост, затем без изменения", "Рост, более слабый рост", "Рост [не]равномерный", "Падение, затем рост", "Без изменения, затем рост", "Рост, более сильн. рост", "Ровный ход", "Падение, затем рост", "Падение..без изменения", "Падение..более слабое падение", "[Не]Равномерное падение", "Рост, затем падение", "Без изменения, затем падение", "Падение, затем более сильное"], "cloudCover": ["Не определено", "Облаков нет совсем", "1 и менее (включая и следы облаков)", "2-3", "4", "5", "6", "7-8", "9 и более, но есть просветы", "10 (Все небо покрыто облаками, просветы отсутствуют)", "Неба не видно или количество облаков определить нельзя"], "cloudAmount": ["Не определено", "Облаков нет совсем", "1 и менее (включая и следы облаков)", "2-3", "4", "5", "6", "7-8", "9 и более, но есть просветы", "10 (Все небо покрыто облаками, просветы отсутствуют)", "Неба не видно или количество облаков определить нельзя"], "cloudCL": ["(/)Облака не видны", "(0)Облаков нет", "(1)Cu hum, Cu fr (Frnb нет)", "(2)Cu med, Cu cing в сочетании с Cu hum,Cu fr,Sc", "(3)Кучево-дождевые лысые Cb calv", "(4)Слоисто-кучевые из кучевых и кучево-дождевых", "(5)Слоисто-кучевые не из кучевых и кучево-дождевых", "(6)Все слоистые облока (St neb,St und, St fr)", "(7)Слоисто-разорванные, кучевые разорванные", "(8)Кучевые и сл.кучевые с основаниями на разных уровнях", "(9) Кучево-дождевые волосатые(с наковальней)"], "cloudCM": ["(/)Облока не видны", "﻿(0)Облаков нет", "﻿﻿﻿(1)Высоко-слоистые просвечивающие(Ac trans)", "(2)Высоко-слоистые непросвечивающие(Ас ор) или NS", "(3)Ac trans на одном уровне. Существенно не меняются", "(4)Высоко-кучевые чечевицеобразные (Ac lent)", "(5)Ac trans в виде гряд,неск.слоев или Ас ор,уплотняются", "(6)Высоко-кучевые из кучевых или кучево-дождевых", "(7)﻿﻿﻿﻿Ac trans-неск.слоев или Ас ор (вместе С AS,Ns)", "(8)﻿﻿﻿﻿Высоко-кучевые башенковидные,хлопьевидные", "(9)﻿﻿﻿Высоко-кучевые при хаотическом виде неба"], "cloudCH": ["(/)Облака не видны", "(0)Облаков нет", "(1)Ci fib,Ci unc,Ci vert,Ci int Количество не увеличивается", "(2)Ci sp (Ci cast,Ci floc) Количество не увеличивается", "(3)Ci sp из наковален кучево-дождевых", "(4)Ci fib,Ci unc,Ci vert,Ci int Уплотняются,распространяются", "(5)Cs и Сi или одни Cs. Распространяются,менее 45 град", "(6)Cs и Сi или одни Cs. Распространяются,более 45 град", "(7)Cs покрывают все небо", "(8)Cs не распространяющиеся и не покрывающие небо", "(9)Перисто-кучевые (Cc)"], "cloudHeight": ["Не определна", "Менее 50", "50-100", "100-200", "200-300", "300-600", "600-1000", "1000-1500", "1500-2000", "2000-2500", "2500 и более облаков CL и СM нет"], "weatherIndicator": ["Нет данных", "Нет явлений", "Включена"], "weatherAtTime": ["(00) Условия равития облаков неизвестны", "(01) Облака рассеивались(менее развиты)", "(02) Состояние неба без изменений", "(03) Облака образовывались или развивались", "(04) Видимость ухкдшена из-за дыма или вулк.пепла", "(05) Мгла", "(06) Пыль в воздухе, но поднятая не на станции", "(07) Пыль или песок поднятые на станции или вблизи", "(08) Пыльные или песчаные вихри на станции или вблизи", "(09) Пыльная или песчаная буря ", "(10) Дымка(видимость менее 1000 м)", "(11) Поземный [ледяной]туман клочками,полосами", "(12) Поземный [ледяной]туман более или менее сплошной", "(13) Зарница", "(14) Осадки в поле зрения(не достигают поверхности)", "(15) Осадки в поле зрения(достигают поверхности)более 5 км", "(16) Осадки в поле зрения(достигают поверхности)поблизости", "(17) Гроза в срок,но осадков нет", "(18) Шквал на станции или в поле зрения", "(19) Смерчь(смерчи) на станции или в поле зрения", "(20) Морось или снежные зерна(В течении последнего часа)", "(21) Дождь(В течении последнего часа)", "(22) Снег(В течении последнего часа)", "(23) Дожь+Снег или ледяной дождь(В течении последнего часа)", "(24) Морось или дождь с образованием гололеда(Не в срок)", "(25) Ливневой дождь(В течении последнего часа)", "(26) Ливневой дождь[дождь+снег](В течении последнего часа)", "(27) Град,ледяная или снежная крупа с дождем или без(Не в срок)", "(28) Туман[ледяной туман](В течении последнего часа)", "(29) Гроза с осадками или без них(В течении последнего часа)", "(30) Слабая(умеренная)пыльная(песчаная)буря-Ослабевает", "(31) Слабая(умеренная)пыльная(песчаная)буря-Без изменения", "(32) Слабая(умеренная)пыльная(песчаная)буря-Усилилась", "(33) Сильная пыльная(песчаная)буря-Ослабевает", "(34) Сильная пыльная(песчаная)буря-Без изменения", "(35) Сильная пыльная(песчаная)буря-Усилилась", "(36) Слабый или умеренный поземок", "(37) Сильный поземок", "(38) Слабая или умеренная низовая метель", "(39) Сильная низовая метель", "(40) Туман или ледяной туман в окрестности", "(41) Туман или ледяной туман местами-Ослабевает", "(42) Туман или ледяной туман Небо видно-Ослабевает", "(43) Туман или ледяной туман Неба не видно-Ослабевает", "(44) Туман или ледяной туман Небо видно-Без изменения", "(45) Туман или ледяной туман Неба не видно-Без изменения", "(46) Туман или ледяной туман Небо видно-Усилился", "(47) Туман или ледяной туман Неба не видно-Усилился", "(48) Туман с отложением твердого осадка Небо видно", "(49) Туман с отложением твердого осадка Неба не видно", "(50) Морось с перерывами слабая", "(51) Морось непрерывная слабая", "(52) Морось с перерывами умеренная", "(53) Морось непрерывная умеренная", "(54) Морось с перерывами сильная", "(55) Морось непрерывная сильная", "(56) Морось слабая, образующая гололед", "(57) Морось умеренная или сильная, образующая гололед", "(58) Морось слабая с дождем", "(59) Морось умеренная или сильная с дождем", "(60) Дождь с перерывами, слабый", "(61) Дождь непрерывный слабый", "(62) Дождь с перерывами, умеренный", "(63) Дождь непрерывный, умеренный", "(64) Дождь с перерывами, сильный", "(65) Дождь непрерывный, сильный", "(66) Дождь слабый, образующий гололед", "(67) Дождь умеренный или сильный, образующий гололед", "(68) Дождь или морось со снегом, слабые", "(69) Дождь или морось со снегом, умеренные или сильные", "(70) Снег с перерывами, слабый", "(71) Снег непрерывный, слабый", "(72) Снег с перерывами, умеренный", "(73) Снег непрерывный, умеренный", "(74) Снег с перерывами, сильный", "(75) Снег непрерывный,  сильный", "(76) Ледяные иглы С туманом или без него", "(77) Снежные зерна С туманом или без него", "(78) Отдельные ледяные кристаллы С туманом или без него", "(79) Ледяной дождь", "(80) Ливневой дождь слабый", "(81) Ливневой дождь умеренный или сильный", "(82) Ливневой дождь очень сильный", "(83) Ливневой дождь со снегом, слабый", "(84) Ливневой дождь со снегом, умеренный или сильный", "(85) Ливневой снег, слабый", "(86) Ливневой снег умеренный или сильный", "(87) Ледяная(снежная) крупа слабая,с дождем,снегом или без", "(88) Ледяная(снежная) крупа умеренная(сильная),с дождем,снегом или без", "(89) Град слабый с дождем,со снегом и дождем или без них", "(90) Град умеренный(сильный),со снегом и дождем или без них", "(91) Гроза,дождь слабый(в течении последнего часа)", "(92) Гроза,дождь умеренный(сильный)(в течении последнего часа)", "(93) Гроза,снег,дождь+снег,град,крупа слабые(последний час)", "(94) Гроза,снег,дождь+снег,град,крупа умеренные(сильные)(последний час)", "(95) Гроза слабая(умеренная)с дождем(снегом) (В срок)", "(96) Гроза  слабая(умеренная)с градом или крупой (Всрок)", "(97) Гроза сильная с дождем(снегом),без града или крупы (В срок)", "(98) Гроза с песчаной(пыльной) бурей.Осадки видны или нет(В срок)", "(99) Гроза сильная с градом или крупой (В срок)"], "weatherW": ["(0) Ясно или облачность не более 5 б", "(1) Меняющаяся облачность (временами >5 или<5)", "(2) Пасмурно или облачность >5 б", "(3) Песчаная(пыльная) буря или поземок(низовая метель)", "(4) Туман или ледяной туман или сильная мгла", "(5) Морось", "(6) Дождь", "(7) Снег или дождь со снегом", "(8) Ливневые осадки", "(9) Гроза с осадками или без них"], "shipDirection": ["Неизвестно", "Хода нет", "На СВ", "На В", "На ЮВ", "На Ю", "На ЮЗ", "На З", "На СЗ", "На С"], "shipSpeed": ["0 узлов", "1-5 узлов", "6-10 узлов", "11-15 узлов", "16-20 узлов", "21-25 узлов", "26-30 узлов", "31-35 узлов", "36-40 узлов", "Более 40 узлов"], "waveDirection": ["Не определено", "Волн нет", "5-14°", "15-24°", "25—34°", "35-44°", "45-54°", "55—64°", "65—74°", "75—84°", "85—94°", "95—104°", "105—114°", "115—124°", "125—134°", "135-144°", "145—154°", "155-164°", "165—174°", "175—184°", "185—194°", "195—204°", "205—214°", "215-224°", "225-234°", "235—244°", "245-254°", "255-264°", "265—274°", "275—284°", "285—294°", "295-304°", "305—314°", "315-324°", "325-334°", "335-344°", "345-354°", "355—0°"], "causeIcing": ["Нет обледенения", "Морские брызги", "Туман", "Брызги и туман", "Дождь", "Брызги и дождь"], "charactIcing": ["Лед не нарастает", "Лед нарастает медленно (0.6 см/ч и менее)", "Лед нарастает быстро (0.7 см/ч и более)", "Лед тает или взламывается медленно", "Лед тает или взламывается быстро"], "cohesion": ["В поле зрения морского льда нет", "В канале более 1 мили или в неподвижном льду(кромка не видна)", "Отдельные льдины,дрейф.лед 1-3 бала", "Разреженный дрейфующий лед от 4 до 6 баллов", "Сплоченный дрейфующий лед от 7 до 8 баллов", "Очень сплоченный 9 баллов, но менее 10", "Полосы и пятна дрейфующего льда с отдельными льдинами", "Полосы и пятна (очень)сплоченного с участками меньшей сплоченности", "Припай,за кромкой отдельные льдины,редкий(разреженный) дрейфующий лед", "Припай,за кромкой очень сплоченный или сплоченный дрейф.лед", "Определить невозможно"], "age": ["(начальный)Ледяные иглы,ледяное сало,снежура,шуга", "Ниласовые льды до 10см(Склянка,темный или светлый нилас,блинчатый)", "Молодые льды 10-30см(серый,серо-белый)", "Преобладает молодой лед(начальные виды) +однолетний лед", "Преобладает тонкий однолетний лед+начальные виды+ молодой лед", "Тонкий однолетний лед 30-70см", "Однолетний лед 70-120см,толстый однолетний >120cм + тонкий однолетний", "Средний и толстый однолетний", "Однолетний средний и толстый однолетний+старый >2м", "Преобладает старый лед", "Определить невозможно"], "icebergs": ["Материковый лед отсутствует", "1-5 айсбергов,кусков.обломков нет", "6-10 айсбергов,кусков.обломков нет", "11-20 айсбергов,кусков.обломков нет", "До 10 кусков или обломков,айсбергов нет", "Более 10 кусков и обломков,айсбергов нет", "1-5 айсбергов с кусками и обломками", "6-10 айсбергов с кусками и обломками", "11-20 айсбергов с кусками и обломками", "Более 20 айсбергов с кусками и обломками", "Определить невозможно"], "iceEdge": ["У берега или в заприпайной прогалине", "Северо-Восток", "Восток", "Юго-Восток", "Юг", "Юго-Запад", "Запад", "Северо-Запад", "Север", "Не определено(Судно во льдах)", "Затруднено определение кромки"], "iceConditions": ["Чистая вода с отдельными льдинами", "Легкопроходимый,условия улучшаются", "Легкопроходимый,условия не изменяются", "Легкопроходимый,условия ухудшаются", "Труднопроходимый,условия улучшаются", "Труднопроходимый,условия не изменяются", "Труднопроходимый,условия ухудшаются(развивается)", "Слабое сжатие льда (0-1 балл)", "Умеренное или сильное сжатие(2-3 балла)", "Судно затерто льдами", "Определить невозможно"]};
let kn01StateInitialized = false;
let lastStatePayload = null;

function getNodeText(id){
  const el = document.getElementById(id);
  if(!el) return "";
  return ('value' in el && el.value !== undefined && el.value !== null && el.value !== "") ? String(el.value) : String(el.textContent || "");
}

function parseFirstNumber(text){
  const m = String(text || "").replace(/,/g, '.').match(/-?\d+(?:\.\d+)?/);
  return m ? m[0] : "";
}

function parseGpsDayTime(){
  const now = new Date();
  const dateText = getNodeText('gps_date_global');
  const timeText = getNodeText('gps_time_global');
  const dateMatch = String(dateText).match(/(\d{1,2})[^\d](\d{1,2})[^\d](\d{2,4})/);
  const timeMatch = String(timeText).match(/(\d{1,2})/);
  return {
    day: dateMatch ? String(dateMatch[1]).padStart(2,'0') : String(now.getDate()).padStart(2,'0'),
    hour: timeMatch ? String(timeMatch[1]).padStart(2,'0') : String(now.getHours()).padStart(2,'0')
  };
}

function parseWindBriefText(){
  const brief = getNodeText('wind_apparent_brief_main');
  const matches = String(brief).replace(/,/g, '.').match(/(-?\d+(?:\.\d+)?)\D+(-?\d+(?:\.\d+)?)/);
  return {
    direction: matches ? matches[1] : parseFirstNumber(getNodeText('wind_sensor1_brief')),
    speed: matches ? matches[2] : ''
  };
}

function fillSelectOptions(selectId, values, includeBlank=false){
  const el = document.getElementById(selectId);
  if(!el) return;
  const current = el.value;
  el.innerHTML = '';
  if(includeBlank){
    const opt = document.createElement('option');
    opt.value = '';
    opt.textContent = '';
    el.appendChild(opt);
  }
  (values || []).forEach(value => {
    const opt = document.createElement('option');
    opt.value = value;
    opt.textContent = value;
    el.appendChild(opt);
  });
  if((values || []).includes(current)){
    el.value = current;
  }else if(includeBlank){
    el.value = '';
  }else if(el.options.length){
    el.selectedIndex = 0;
  }
}

function setKnValue(id, value){
  const el = document.getElementById(id);
  if(!el) return;
  el.value = value ?? '';
}

function getKnValue(id){
  const el = document.getElementById(id);
  return el ? (el.value || '') : '';
}

function sanitizeCoord(value){
  if(value == null) return '';
  const match = String(value).replace(',', '.').match(/-?\d+(?:\.\d+)?/);
  return match ? match[0] : '';
}

function quadrantFromCoords(lat, lon){
  const latN = Number(sanitizeCoord(lat));
  const lonN = Number(sanitizeCoord(lon));
  if(!Number.isFinite(latN) || !Number.isFinite(lonN)) return 'СВ';
  if(latN >= 0 && lonN >= 0) return 'СВ';
  if(latN < 0 && lonN >= 0) return 'ЮВ';
  if(latN < 0 && lonN < 0) return 'ЮЗ';
  return 'СЗ';
}

function windDirectionToLabel(direction){
  const deg = (((toNum(direction) % 360) + 360) % 360);
  const names = [
    ['Штиль',0],['С',0],['ССВ',22.5],['СВ',45],['ВСВ',67.5],['В',90],['ВЮВ',112.5],['ЮВ',135],
    ['ЮЮВ',157.5],['Ю',180],['ЮЮЗ',202.5],['ЮЗ',225],['ЗЮЗ',247.5],['З',270],['СЗ',315],['ССЗ',337.5]
  ];
  let best = 'Штиль';
  let bestDelta = Infinity;
  names.forEach(([label, angle]) => {
    const delta = Math.min(Math.abs(deg - angle), 360 - Math.abs(deg - angle));
    if(delta < bestDelta){ bestDelta = delta; best = label; }
  });
  return best;
}

function visibilityToLabel(value){
  const n = toNum(value, NaN);
  if(!Number.isFinite(n)) return 'Не определена';
  if(n < 50) return 'Менее 50 м';
  if(n < 200) return '50 м';
  if(n < 500) return '200 м';
  if(n < 1000) return '500 м';
  if(n < 2000) return '1 км';
  if(n < 4000) return '2 км';
  if(n < 10000) return '4 км';
  if(n < 20000) return '10 км';
  if(n < 50000) return '20 км';
  return '50 км и более';
}

function cloudHeightToLabel(value){
  const n = toNum(value, NaN);
  if(!Number.isFinite(n)) return 'Не определна';
  if(n < 50) return 'Менее 50';
  if(n < 100) return '50-100';
  if(n < 200) return '100-200';
  if(n < 300) return '200-300';
  if(n < 600) return '300-600';
  if(n < 1000) return '600-1000';
  if(n < 1500) return '1000-1500';
  if(n < 2000) return '1500-2000';
  if(n < 2500) return '2000-2500';
  return '2500 и более облаков CL и СM нет';
}

function shipDirectionFromCourse(value){
  const deg = (((toNum(value) % 360) + 360) % 360);
  const buckets = [
    ['На С',0], ['На СВ',45], ['На В',90], ['На ЮВ',135], ['На Ю',180], ['На ЮЗ',225], ['На З',270], ['На СЗ',315]
  ];
  let best='Неизвестно', bestDelta=Infinity;
  buckets.forEach(([label, angle]) => {
    const delta = Math.min(Math.abs(deg-angle), 360-Math.abs(deg-angle));
    if(delta < bestDelta){ bestDelta=delta; best=label; }
  });
  return best;
}

function shipSpeedBucket(value){
  const n = toNum(value, NaN);
  if(!Number.isFinite(n) || n <= 0) return '0 узлов';
  if(n <= 5) return '1-5 узлов';
  if(n <= 10) return '6-10 узлов';
  if(n <= 15) return '11-15 узлов';
  if(n <= 20) return '16-20 узлов';
  if(n <= 25) return '21-25 узлов';
  if(n <= 30) return '26-30 узлов';
  if(n <= 35) return '31-35 узлов';
  if(n <= 40) return '36-40 узлов';
  return 'Более 40 узлов';
}

function initKn01Tab(){
  fillSelectOptions('kn_quadrant', KN01_DATA.quadrants);
  fillSelectOptions('kn_wind_dir', KN01_DATA.windDirections);
  fillSelectOptions('kn_visibility', KN01_DATA.visibilities);
  fillSelectOptions('kn_baro_char', KN01_DATA.baroChars, true);
  fillSelectOptions('kn_cloud_cover', KN01_DATA.cloudCover);
  fillSelectOptions('kn_cloud_amount', KN01_DATA.cloudAmount);
  fillSelectOptions('kn_cloud_cl', KN01_DATA.cloudCL);
  fillSelectOptions('kn_cloud_cm', KN01_DATA.cloudCM);
  fillSelectOptions('kn_cloud_ch', KN01_DATA.cloudCH);
  fillSelectOptions('kn_cloud_height', KN01_DATA.cloudHeight);
  fillSelectOptions('kn_weather_indicator', KN01_DATA.weatherIndicator);
  fillSelectOptions('kn_ship_direction', KN01_DATA.shipDirection, true);
  fillSelectOptions('kn_ship_speed', KN01_DATA.shipSpeed, true);
  fillSelectOptions('kn_wave_z1_direction', KN01_DATA.waveDirection);
  fillSelectOptions('kn_wave_z2_direction', KN01_DATA.waveDirection);
  fillSelectOptions('kn_cause_icing', KN01_DATA.causeIcing);
  fillSelectOptions('kn_cohesion', KN01_DATA.cohesion);

  document.querySelectorAll('[data-kn-tab]').forEach(btn => btn.addEventListener('click', () => switchKnSubtab(btn.dataset.knTab)));
  const weatherIndicator = document.getElementById('kn_weather_indicator');
  if(weatherIndicator) weatherIndicator.addEventListener('change', updateKnWeatherControls);
  const causeIcing = document.getElementById('kn_cause_icing');
  if(causeIcing) causeIcing.addEventListener('change', updateKnIcingControls);
  const cohesion = document.getElementById('kn_cohesion');
  if(cohesion) cohesion.addEventListener('change', updateKnIceControls);

  setKnValue('kn_station', 'Kasmeteo_KM');
  updateKnWeatherControls();
  updateKnIcingControls();
  updateKnIceControls();
}

function switchKnSubtab(tabId){
  document.querySelectorAll('[data-kn-tab]').forEach(btn => btn.classList.toggle('active', btn.dataset.knTab === tabId));
  document.querySelectorAll('[data-kn-panel]').forEach(panel => panel.classList.toggle('active', panel.dataset.knPanel === tabId));
}

function updateKnWeatherControls(){
  const enabled = getKnValue('kn_weather_indicator') === 'Включена';
  ['kn_weather_at_time','kn_weather_w1','kn_weather_w2'].forEach(id => {
    const el = document.getElementById(id);
    if(!el) return;
    el.disabled = !enabled;
    if(enabled){
      const values = id === 'kn_weather_at_time' ? KN01_DATA.weatherAtTime : KN01_DATA.weatherW;
      fillSelectOptions(id, values, true);
    }else{
      el.innerHTML = '';
      el.value = '';
    }
  });
}

function updateKnIcingControls(){
  const enabled = getKnValue('kn_cause_icing') !== 'Нет обледенения';
  const el = document.getElementById('kn_charact_icing');
  if(!el) return;
  el.disabled = !enabled;
  if(enabled){
    fillSelectOptions('kn_charact_icing', KN01_DATA.charactIcing, true);
  }else{
    el.innerHTML='';
    el.value='';
  }
}

function updateKnIceControls(){
  const enabled = getKnValue('kn_cohesion') !== 'В поле зрения морского льда нет';
  const map = {kn_age: KN01_DATA.age, kn_icebergs: KN01_DATA.icebergs, kn_ice_edge: KN01_DATA.iceEdge, kn_ice_conditions: KN01_DATA.iceConditions};
  Object.entries(map).forEach(([id, values]) => {
    const el = document.getElementById(id);
    if(!el) return;
    el.disabled = !enabled;
    if(enabled){
      fillSelectOptions(id, values, true);
    }else{
      el.innerHTML='';
      el.value='';
    }
  });
}

function fillKnDefaultsFromState(data, onlyOnce=false){
  if(onlyOnce && kn01StateInitialized) return;
  if(!data) return;
  lastStatePayload = data;
  const now = new Date();
  setKnValue('kn_day', String(now.getDate()).padStart(2,'0'));
  setKnValue('kn_time', String(now.getHours()).padStart(2,'0'));
  setKnValue('kn_lat', sanitizeCoord(data.gps && data.gps.lat) || '59.9');
  setKnValue('kn_lon', sanitizeCoord(data.gps && data.gps.lon) || '030.2');
  setKnValue('kn_station', data.station || getKnValue('kn_station') || 'Kasmeteo_KM');
  const quad = quadrantFromCoords(getKnValue('kn_lat'), getKnValue('kn_lon'));
  setKnValue('kn_quadrant', quad);
  setKnValue('kn_temp', data.main && data.main.temperature_air != null ? data.main.temperature_air : '25.29');
  setKnValue('kn_humidity', data.main && data.main.humidity != null ? data.main.humidity : '13.36');
  const knMainApp = (data.wind && (data.wind.selected_apparent || data.wind.apparent)) || {};
  setKnValue('kn_precip', data.main && data.main.rain_intensity_mm_h != null ? data.main.rain_intensity_mm_h : (data.main && data.main.rain_snow != null ? data.main.rain_snow : '0'));
  setKnValue('kn_wind_dir', windDirectionToLabel(knMainApp.direction));
  setKnValue('kn_wind_speed', knMainApp.speed != null ? knMainApp.speed : '777');
  setKnValue('kn_visibility', visibilityToLabel(data.main && data.main.visibility_m));
  setKnValue('kn_pressure', data.main && data.main.pressure_hpa != null ? data.main.pressure_hpa : '990.35');
  setKnValue('kn_baro_trend', !isNoData(getPressureTrendValue(data)) ? getPressureTrendValue(data) : '-2.87');
  if(!getKnValue('kn_baro_char')) setKnValue('kn_baro_char', '');
  setKnValue('kn_cloud_height', cloudHeightToLabel(data.main && data.main.cloud_base_1));
  if(!getKnValue('kn_cloud_cover')) setKnValue('kn_cloud_cover', 'Не определено');
  if(!getKnValue('kn_cloud_amount')) setKnValue('kn_cloud_amount', 'Не определено');
  if(!getKnValue('kn_cloud_cl')) setKnValue('kn_cloud_cl', '(/)Облака не видны');
  if(!getKnValue('kn_cloud_cm')) setKnValue('kn_cloud_cm', '(/)Облока не видны');
  if(!getKnValue('kn_cloud_ch')) setKnValue('kn_cloud_ch', '(/)Облака не видны');
  if(!getKnValue('kn_weather_indicator')) setKnValue('kn_weather_indicator', 'Нет данных');
  updateKnWeatherControls();
  setKnValue('kn_ship_direction', shipDirectionFromCourse(data.gps && data.gps.course));
  setKnValue('kn_ship_speed', shipSpeedBucket(data.gps && data.gps.speed));
  setKnValue('kn_water_surface_temp', data.main && data.main.water_temperature != null ? data.main.water_temperature : '');
  if(!getKnValue('kn_wave_z1_direction')) setKnValue('kn_wave_z1_direction', 'Не определено');
  if(!getKnValue('kn_wave_z2_direction')) setKnValue('kn_wave_z2_direction', 'Не определено');
  if(!getKnValue('kn_cause_icing')) setKnValue('kn_cause_icing', 'Нет обледенения');
  if(!getKnValue('kn_cohesion')) setKnValue('kn_cohesion', 'В поле зрения морского льда нет');
  updateKnIcingControls();
  updateKnIceControls();
  kn01StateInitialized = true;
}

function fillKnDefaultsFromWebForm(){
  const payload = lastStatePayload || {};
  const gpsTime = parseGpsDayTime();
  const windBrief = parseWindBriefText();
  kn01StateInitialized = false;
  fillKnDefaultsFromState(payload, false);
  setKnValue('kn_day', gpsTime.day);
  setKnValue('kn_time', gpsTime.hour);
  setKnValue('kn_station', getNodeText('headerStation') || getNodeText('gps_station_global') || getKnValue('kn_station') || 'Kasmeteo_KM');
  setKnValue('kn_lat', parseFirstNumber(getNodeText('gps_lat_global')) || getKnValue('kn_lat') || '59.9');
  setKnValue('kn_lon', parseFirstNumber(getNodeText('gps_lon_global')) || getKnValue('kn_lon') || '030.2');
  setKnValue('kn_quadrant', quadrantFromCoords(getKnValue('kn_lat'), getKnValue('kn_lon')));
  setKnValue('kn_temp', parseFirstNumber(getNodeText('main_temperature_air')) || getKnValue('kn_temp'));
  setKnValue('kn_humidity', parseFirstNumber(getNodeText('main_humidity')) || getKnValue('kn_humidity'));
  setKnValue('kn_precip', parseFirstNumber(getNodeText('main_rain_snow')) || getKnValue('kn_precip') || '0');
  const knPayloadApp = (payload.wind && (payload.wind.selected_apparent || payload.wind.apparent)) || {};
  setKnValue('kn_wind_dir', windDirectionToLabel(windBrief.direction || knPayloadApp.direction));
  setKnValue('kn_wind_speed', windBrief.speed || knPayloadApp.speed || getKnValue('kn_wind_speed'));
  setKnValue('kn_visibility', visibilityToLabel(parseFirstNumber(getNodeText('main_visibility_m')) || (payload.main && payload.main.visibility_m)));
  setKnValue('kn_pressure', parseFirstNumber(getNodeText('main_pressure_hpa')) || getKnValue('kn_pressure'));
  setKnValue('kn_baro_trend', parseFirstNumber(getNodeText('main_pressure_trend')) || getKnValue('kn_baro_trend'));
  setKnValue('kn_cloud_height', cloudHeightToLabel(parseFirstNumber(getNodeText('main_cloud_1')) || (payload.main && payload.main.cloud_base_1)));
  setKnValue('kn_ship_direction', shipDirectionFromCourse(parseFirstNumber(getNodeText('gps_course_global')) || (payload.gps && payload.gps.course)));
  setKnValue('kn_ship_speed', shipSpeedBucket(parseFirstNumber(getNodeText('gps_speed_global')) || (payload.gps && payload.gps.speed)));
  setKnValue('kn_water_surface_temp', parseFirstNumber(getNodeText('main_water_temp')) || getKnValue('kn_water_surface_temp'));
  kn01StateInitialized = true;
}

function fillKnDefaultsFromCurrentState(){
  fillKnDefaultsFromWebForm();
}

function knCodeCoordinate(coord, isLat=true){
  try{
    const parts = String(coord).replace(',', '.').split('.');
    const deg = parseInt(parts[0], 10);
    const mins = parseInt((parts[1] || '0').slice(0,1), 10);
    if(!Number.isFinite(deg) || !Number.isFinite(mins)) throw new Error('bad');
    return isLat ? `${String(Math.abs(deg)).padStart(2,'0')}${mins}` : `${String(Math.abs(deg)).padStart(3,'0')}${mins}`;
  }catch(err){
    return isLat ? '999' : '9999';
  }
}

function knCodeCube(quadrant){
  return {'СВ':'1','ЮВ':'3','ЮЗ':'5','СЗ':'7'}[quadrant] || '//';
}

function knCodeTemperature(temp){
  try{
    const t = Number(String(temp).replace(',', '.'));
    if(!Number.isFinite(t)) throw new Error('bad');
    const sign = t < 0 ? '1' : '0';
    return `${sign}${String(Math.abs(Math.trunc(t * 10))).padStart(3,'0')}`;
  }catch(err){ return '////'; }
}

function knCodePressure(pres){
  try{
    let p = Number(String(pres).replace(',', '.'));
    if(!Number.isFinite(p)) throw new Error('bad');
    if(p > 1000) p -= 1000;
    return String(Math.round(p * 10)).padStart(3,'0');
  }catch(err){ return '///'; }
}

function knCodeDeltaPressure(delta){
  try{
    const d = Math.abs(Number(String(delta).replace(',', '.')) * 10);
    if(!Number.isFinite(d)) throw new Error('bad');
    return String(Math.trunc(d)).padStart(3,'0');
  }catch(err){ return '///'; }
}

function knCodeHumidity(hum){
  try{
    const h = Number(String(hum).replace(',', '.'));
    if(!Number.isFinite(h)) throw new Error('bad');
    return String(Math.trunc(h * 100)).padStart(3,'0');
  }catch(err){ return '///'; }
}

function knCodeWindDirection(direction){
  return {'Штиль':'00','С':'00','ССВ':'02','СВ':'05','ВСВ':'07','В':'09','ВЮВ':'11','ЮВ':'14','ЮЮВ':'16','Ю':'18','ЮЮЗ':'20','ЮЗ':'23','ЗЮЗ':'25','З':'27','ЗСЗ':'29','СЗ':'32','ССЗ':'34','Переменное':'36'}[direction] || '//';
}

function knCodeCloudHeight(height){
  return {'Не определена':'/','Не определна':'/','Менее 50':'0','50-100':'1','100-200':'2','200-300':'3','300-600':'4','600-1000':'5','1000-1500':'6','1500-2000':'7','2000-2500':'8','2500 и более облаков CL и СM нет':'9'}[height] || '/';
}

function knCodeVisibility(visibility){
  return {'Менее 50 м':'90','50 м':'91','200 м':'92','500 м':'93','1 км':'94','2 км':'95','4 км':'96','10 км':'97','20 км':'98','50 км и более':'99','Не определена':'//'}[visibility] || '//';
}

function knCodeCloudCover(cover){
  return {'Не определено':'/','Облаков нет совсем':'0','1 и менее (включая и следы облаков)':'1','2-3':'2','4':'3','5':'4','6':'5','7-8':'6','9 и более, но есть просветы':'7','10 (Все небо покрыто облаками, просветы отсутствуют)':'8','Неба не видно или количество облаков определить нельзя':'9'}[cover] || '/';
}

function knCodeBaro(baro){
  return {'Рост, затем падение':'8','Рост, затем без изменения':'1','Рост, более слабый рост':'1','Рост [не]равномерный':'2','Падение, затем рост':'5','Без изменения, затем рост':'3','Рост, более сильн. рост':'3','Ровный ход':'4','Падение..без изменения':'6','Падение..более слабое падение':'6','[Не]Равномерное падение':'7','Без изменения, затем падение':'8','Падение, затем более сильное':'8'}[baro] || '/';
}

function knCodeAmount(amount, cl, cm, ch){
  const amountMap = {'Не определено':'/','Облаков нет совсем':'0','1 и менее (включая и следы облаков)':'1','2-3':'2','4':'3','5':'4','6':'5','7-8':'6','9 и более, но есть просветы':'7','10 (Все небо покрыто облаками, просветы отсутствуют)':'8','Неба не видно или количество облаков определить нельзя':'9'};
  const clMap = {'(/)Облака не видны':'/','(0)Облаков нет':'0','(1)Cu hum, Cu fr (Frnb нет)':'1','(2)Cu med, Cu cing в сочетании с Cu hum,Cu fr,Sc':'2','(3)Кучево-дождевые лысые Cb calv':'3','(4)Слоисто-кучевые из кучевых и кучево-дождевых':'4','(5)Слоисто-кучевые не из кучевых и кучево-дождевых':'5','(6)Все слоистые облока (St neb,St und, St fr)':'6','(7)Слоисто-разорванные, кучевые разорванные':'7','(8)Кучевые и сл.кучевые с основаниями на разных уровнях':'8','(9) Кучево-дождевые волосатые(с наковальней)':'9'};
  const cmMap = {'(/)Облока не видны':'/','﻿(0)Облаков нет':'0','(0)Облаков нет':'0','﻿﻿﻿(1)Высоко-слоистые просвечивающие(Ac trans)':'1','(2)Высоко-слоистые непросвечивающие(Ас ор) или NS':'2','(3)Ac trans на одном уровне. Существенно не меняются':'3','(4)Высоко-кучевые чечевицеобразные (Ac lent)':'4','(5)Ac trans в виде гряд,неск.слоев или Ас ор,уплотняются':'5','(6)Высоко-кучевые из кучевых или кучево-дождевых':'6','(7)﻿﻿﻿﻿Ac trans-неск.слоев или Ас ор (вместе С AS,Ns)':'7','(8)﻿﻿﻿﻿Высоко-кучевые башенковидные,хлопьевидные':'8','(9)﻿﻿﻿Высоко-кучевые при хаотическом виде неба':'9'};
  const chMap = {'(/)Облака не видны':'/','(0)Облаков нет':'0','(1)Ci fib,Ci unc,Ci vert,Ci int Количество не увеличивается':'1','(2)Ci sp (Ci cast,Ci floc) Количество не увеличивается':'2','(3)Ci sp из наковален кучево-дождевых':'3','(4)Ci fib,Ci unc,Ci vert,Ci int Уплотняются,распространяются':'4','(5)Cs и Сi или одни Cs. Распространяются,менее 45 град':'5','(6)Cs и Сi или одни Cs. Распространяются,более 45 град':'6','(7)Cs покрывают все небо':'7','(8)Cs не распространяющиеся и не покрывающие небо':'8','(9)Перисто-кучевые (Cc)':'9'};
  const test = `${amountMap[amount] || '/'}${clMap[cl] || '/'}${cmMap[cm] || '/'}${chMap[ch] || '/'}`;
  return test !== '////' ? `8${test}` : '';
}

function knCodeDirection(direction){
  return {'Неизвестно':'9','Хода нет':'0','На СВ':'1','На В':'2','На ЮВ':'3','На Ю':'4','На ЮЗ':'5','На З':'6','На СЗ':'7','На С':'8'}[direction] || '/';
}

function knCodeSpeed(speed){
  return {'0 узлов':'0','1-5 узлов':'1','6-10 узлов':'2','11-15 узлов':'3','16-20 узлов':'4','21-25 узлов':'5','26-30 узлов':'6','31-35 узлов':'7','36-40 узлов':'8','Более 40 узлов':'9'}[speed] || '/';
}

function generateKnCode(){
  const station = getKnValue('kn_station');
  const day = getKnValue('kn_day');
  const time = getKnValue('kn_time');
  const lat = getKnValue('kn_lat');
  const lon = getKnValue('kn_lon');
  const quadrant = getKnValue('kn_quadrant');
  const temp = getKnValue('kn_temp');
  const humidity = getKnValue('kn_humidity');
  const windDir = getKnValue('kn_wind_dir');
  const windSpeed = getKnValue('kn_wind_speed');
  const visibility = getKnValue('kn_visibility');
  const pressure = getKnValue('kn_pressure');
  const baroTrend = getKnValue('kn_baro_trend');
  const baroChar = getKnValue('kn_baro_char');
  const cloudCover = getKnValue('kn_cloud_cover');
  const cloudAmount = getKnValue('kn_cloud_amount');
  const cloudCL = getKnValue('kn_cloud_cl');
  const cloudCM = getKnValue('kn_cloud_cm');
  const cloudCH = getKnValue('kn_cloud_ch');
  const cloudHeight = getKnValue('kn_cloud_height');
  const weatherIndicator = getKnValue('kn_weather_indicator');
  const weatherAtTime = getKnValue('kn_weather_at_time');
  const weatherW1 = getKnValue('kn_weather_w1');
  const weatherW2 = getKnValue('kn_weather_w2');
  const shipDirection = getKnValue('kn_ship_direction');
  const shipSpeed = getKnValue('kn_ship_speed');

  const codedDay = String(day).padStart(2, '0');
  const codedTime = String(time).padStart(2, '0');
  const codedLat = knCodeCoordinate(lat, true);
  const codedLon = knCodeCoordinate(lon, false);
  const codedCub = knCodeCube(quadrant);
  const codedIx = weatherIndicator === 'Включена' ? '1' : '3';
  const codedH = knCodeCloudHeight(cloudHeight);
  const codedVV = knCodeVisibility(visibility);
  const codedN = knCodeCloudCover(cloudCover);
  const codedDd = knCodeWindDirection(windDir);
  const codedFf = String(parseInt(String(windSpeed).split('.')[0] || '0', 10)).padStart(2, '0');
  const codedSnTTT = knCodeTemperature(temp);
  const codedUUU = knCodeHumidity(humidity);
  const codedPPPP = knCodePressure(pressure);
  const codeda = knCodeBaro(baroChar);
  const codedppp = knCodeDeltaPressure(baroTrend);
  const codedAmount = knCodeAmount(cloudAmount, cloudCL, cloudCM, cloudCH);
  const codedWW = weatherAtTime && weatherAtTime.startsWith('(') ? weatherAtTime.slice(1,3) : '//';
  const codedW1 = weatherW1 && weatherW1.startsWith('(') ? weatherW1[1] : '/';
  const codedW2 = weatherW2 && weatherW2.startsWith('(') ? weatherW2[1] : '/';
  const weatherCoded = weatherIndicator === 'Включена' ? ` 7${codedWW}${codedW1}${codedW2}` : '';
  const codedDirection = knCodeDirection(shipDirection);
  const codedSpeed = knCodeSpeed(shipSpeed);

  const section0 = `BBXX ${station} ${codedDay}${codedTime}1 99${codedLat} ${codedCub}${codedLon}`;
  const section1 = `1${codedIx}${codedH}${codedVV} ${codedN}${codedDd}${codedFf} 1${codedSnTTT} 29${codedUUU} 4${codedPPPP} 5${codeda}${codedppp} 6${'000'}${'5'}${weatherCoded} ${codedAmount}`;
  const section2 = `222${codedDirection}${codedSpeed} 00252 39999`;
  const finalCode = [section0, section1, section2].join('\n');
  const out = document.getElementById('kn_output');
  if(out) out.value = finalCode;
  switchKnSubtab('kn_code');
}

function downloadKnCode(){
  const text = document.getElementById('kn_output') ? document.getElementById('kn_output').value : '';
  if(!text.trim()) generateKnCode();
  const payload = document.getElementById('kn_output') ? document.getElementById('kn_output').value : '';
  if(!payload.trim()) return;
  const blob = new Blob([payload], {type: 'text/plain;charset=utf-8'});
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  const now = new Date();
  const filename = `${String(now.getFullYear()).slice(2)}${String(now.getMonth()+1).padStart(2,'0')}${String(now.getDate()).padStart(2,'0')}${String(now.getHours()).padStart(2,'0')}.${String(now.getMinutes()).padStart(2,'0')}.txt`;
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}


async function loadServerInfo(){
  try{
    const resp = await fetch('/api/server_info', {cache:'no-store'});
    const data = await resp.json();
    setText('lanUrl', data.lan_url || `${location.protocol}//${location.host}`);
  }catch(err){
    setText('lanUrl', `${location.protocol}//${location.host}`);
  }
}

async function refreshData(){
  try{
    const resp = await fetch('/api/state', {cache:'no-store'});
    const data = await resp.json();
    lastStatePayload = data;

    setText('headerStation', data.station);
    const systemStatusIndicator = getSystemStatusIndicator(data);
    setStatusIndicator('headerStatus', systemStatusIndicator.level, systemStatusIndicator.label);
    const selectedBoardLabel = formatBoardSide((data.wind && data.wind.selected_side) || (data.main && data.main.selected_board));
    setText('headerSelectedBoard', selectedBoardLabel);
    setText('mainSelectedBoardTop', selectedBoardLabel);
    setText('main_selected_board', selectedBoardLabel);
    setText('windSelectedBoardTop', selectedBoardLabel);
    setText('windSelectedBoardScene', selectedBoardLabel);
    setText('headerUpdated', data.updated_at);

    setText('main_station', data.station);
    setText('main_temperature_air', formatValue(data.main.temperature_air, '°C', 1));
    setText('main_humidity', formatValue(data.main.humidity, '%', 1));
    setText('main_dew_point', formatValue(data.main.dew_point, '°C', 1));
    setText('main_visibility_m', formatValue(data.main.visibility_m, 'м', 0));
    setText('main_rain_snow', formatValue(data.main.rain_snow, 'mm/h', 1));
    setText('main_qnh', formatValue(data.main.qnh, 'hPa', 2));
    setText('main_qfe', formatValue(data.main.qfe, 'hPa', 2));
    setText('main_pressure_hpa', formatValue(data.main.pressure_hpa, 'hPa', 2));
    setText('main_pressure_trend', formatValue(getPressureTrendValue(data), 'hPa/3ч', 2));
    setText('main_cloud_1', formatValue(data.main.cloud_base_1, 'м', 0));
    setText('main_cloud_2', formatValue(data.main.cloud_base_2, 'м', 0));
    setText('main_cloud_3', formatValue(data.main.cloud_base_3, 'м', 0));
    setText('main_water_temp', formatValue(data.main.water_temperature, '°C', 1));
    setStatusIndicator('main_system_status', systemStatusIndicator.level, systemStatusIndicator.label);
    setText('main_updated_at', data.updated_at);

    const mainApp = (data.wind && (data.wind.selected_apparent || data.wind.apparent)) || {};
    const mainTrue = (data.wind && (data.wind.calculated_true || data.wind.true)) || {};
    const boardLeftData = (data.wind && data.wind.boards && data.wind.boards.left) || (data.wind && data.wind.apparent) || {};
    const boardRightData = (data.wind && data.wind.boards && data.wind.boards.right) || (data.wind && data.wind.true) || {};

    setText(
      'wind_apparent_brief_main',
      isNoData(mainApp.direction) || isNoData(mainApp.speed)
        ? 'Н.Д'
        : `${Number(mainApp.direction).toFixed(1)}°, ${Number(mainApp.speed).toFixed(1)} м/с`
    );

    setText(
      'wind_true_brief_main',
      isNoData(mainTrue.direction) || isNoData(mainTrue.speed)
        ? 'Н.Д'
        : `${Number(mainTrue.direction).toFixed(1)}°, ${Number(mainTrue.speed).toFixed(1)} м/с`
    );

    setText('main_pressure_trend_big', formatValue(getPressureTrendValue(data), 'hPa/3ч', 2));

    setText('act_left_pyr', formatValue(data.actino.left.pyranometer, 'W/m²', 1));
    setText('act_left_dsrc3_direct', formatValue(data.actino.left.dsrc3_direct, 'W/m²', 1));
    setText('act_left_dsrc3_reverse', formatValue(data.actino.left.dsrc3_reverse, 'W/m²', 1));
    setText('act_left_longwave', formatValue(data.actino.left.longwave, 'W/m²', 1));
    setText('act_left_dfarc', formatValue(data.actino.left.dfarc, 'W/m²', 1));
    setText('act_right_pyr', formatValue(data.actino.right.pyranometer, 'W/m²', 1));
    setText('act_right_dsrc3_direct', formatValue(data.actino.right.dsrc3_direct, 'W/m²', 1));
    setText('act_right_dsrc3_reverse', formatValue(data.actino.right.dsrc3_reverse, 'W/m²', 1));
    setText('act_right_longwave', formatValue(data.actino.right.longwave, 'W/m²', 1));
    setText('act_right_dfarc', formatValue(data.actino.right.dfarc, 'W/m²', 1));
    setText('act_uv_index_common', formatValue(data.actino.common.uv_index, '', 1));
    setText('act_uv_w_common', formatValue(data.actino.common.uv_radiation_wm2, 'W/m²', 1));
    setText('act_uv_micro_common', formatValue(data.actino.common.uv_micro_wm2, 'uW/m²', 1));

    const sensor1 = {
      direction: toNum(boardLeftData.direction),
      speed: toNum(boardLeftData.speed),
      ship_angle: toNum(boardLeftData.ship_angle)
    };
    const sensor2 = {
      direction: toNum(boardRightData.direction),
      speed: toNum(boardRightData.speed),
      ship_angle: toNum(boardRightData.ship_angle)
    };
    const mainWindApp = {
      direction: toNum(mainApp.direction),
      speed: toNum(mainApp.speed),
      ship_angle: toNum(mainApp.ship_angle)
    };
    const mainWindTrue = {
      direction: toNum(mainTrue.direction),
      speed: toNum(mainTrue.speed),
      ship_angle: toNum(mainTrue.ship_angle)
    };

    const boardVectors = buildBoard3DVectors(sensor1, sensor2, data.wind.vector3d || {x:0,y:0,z:0});
    setText('wind_left_x', formatValue(boardVectors.left.x, '', 2));
    setText('wind_left_y', formatValue(boardVectors.left.y, '', 2));
    setText('wind_left_z', formatValue(boardVectors.left.z, '', 2));
    setText('wind_right_x', formatValue(boardVectors.right.x, '', 2));
    setText('wind_right_y', formatValue(boardVectors.right.y, '', 2));
    setText('wind_right_z', formatValue(boardVectors.right.z, '', 2));

    setText(
      'wind_sensor1_brief',
      isNoData(sensor1.direction) || isNoData(sensor1.speed)
        ? 'Н.Д'
        : `Левый борт: ${Number(sensor1.direction).toFixed(1)}°, ${Number(sensor1.speed).toFixed(1)} м/с`
    );

    setText(
      'wind_sensor2_brief',
      isNoData(sensor2.direction) || isNoData(sensor2.speed)
        ? 'Н.Д'
        : `Правый борт: ${Number(sensor2.direction).toFixed(1)}°, ${Number(sensor2.speed).toFixed(1)} м/с`
    );

    const pm1 = Math.max(0, toNum(data.extra.value_1) * 1.7);
    const pm25 = Math.max(0, toNum(data.extra.value_2) * 0.8);
    const pm10 = Math.max(0, toNum(data.extra.value_3) / 35);
    const tsp = pm25 + pm10;
    setText('dust_pm1', formatValue(pm1, 'μg/m³', 1));
    setText('dust_pm25', formatValue(pm25, 'μg/m³', 1));
    setText('dust_pm10', formatValue(pm10, 'μg/m³', 1));
    setText('dust_tsp', formatValue(tsp, 'μg/m³', 1));
    setText('dust_status', data.extra.status);
    setText('dust_visibility', formatValue(data.main.visibility_m, 'м', 0));
    setText('dust_note', `Временный web-блок. Значения рассчитываются из доступных каналов до подключения реального анализатора пыли.`);

    const temp = toNum(data.main.temperature_air);
    const hum = toNum(data.main.humidity);
    const shear = Math.abs(sensor2.speed - sensor1.speed);
    setText('aero_t2', `${temp.toFixed(1)} °C`);
    setText('aero_t10', `${(temp - 0.7).toFixed(1)} °C`);
    setText('aero_t50', `${(temp - 2.1).toFixed(1)} °C`);
    setText('aero_h50', `${Math.max(0, hum - 9).toFixed(0)} %`);
    setText('aero_shear', `${shear.toFixed(1)} м/с`);
    setText('aero_layer', `${data.main.cloud_base_1} м`);
    setText('aero_note', 'Пока как дополнительный блок: высотные значения вычисляются оценочно на основе доступных датчиков.');

    const specA = toNum(data.actino.left.pyranometer);
    const specB = toNum(data.actino.right.pyranometer);
    const specC = (toNum(data.actino.left.longwave) + toNum(data.actino.right.longwave)) / 2;
    const peak = Math.max(toNum(data.actino.left.dsrc3_direct), toNum(data.actino.right.dsrc3_direct));
    setText('spec_a', `${specA.toFixed(0)}`);
    setText('spec_b', `${specB.toFixed(0)}`);
    setText('spec_c', `${specC.toFixed(0)}`);
    setText('spec_peak', `${peak.toFixed(0)}`);
    setText('spec_uv', `${toNum(data.actino.common.uv_index).toFixed(1)}`);
    setText('spec_status', 'ONLINE');
    setText('spec_note', 'Пока как дополнительный блок: спектральные каналы собраны из текущих актинометрических данных.');

    const wt = toNum(data.main.water_temperature);
    const lapsePer100 = 0.58 + Math.min(0.22, shear * 0.02) + Math.max(0, (100 - hum) * 0.0025);
    const profilePoints = Array.from({length: 11}, (_, idx) => {
      const depth = idx * 100;
      const cooling = lapsePer100 * idx;
      const waveMix = Math.sin(idx * 0.72) * 0.12;
      const marineStabilizer = (wt - temp) * 0.015 * Math.max(0, 3 - idx);
      const value = temp - cooling + waveMix + marineStabilizer;
      return {depth, temp: Number(value.toFixed(1))};
    });
    profilePoints.forEach(point => {
      setText(`tp_t${point.depth}`, `${point.temp.toFixed(1)} °C`);
    });
    setText('tp_grad', `${lapsePer100.toFixed(2)} °C/100м`);
    drawTemperatureProfile('tpProfileSvg', profilePoints);

    const buoy = data.buoy || {};
    setText('buoy_collection_time', buoy.collection_time);
    setText('buoy_longitude', buoy.longitude);
    setText('buoy_latitude', buoy.latitude);
    setText('buoy_wave_direction', formatValue(buoy.wave_direction, '°', 0));
    setText('buoy_voltage', formatValue(buoy.voltage, 'В', 2));
    setText('buoy_temperature', formatValue(buoy.temperature, '°C', 1));
    setText('buoy_autonomy_time_hours', formatValue(buoy.autonomy_time_hours, 'ч', 1));
    setText('buoy_swell_wave_period', formatValue(buoy.swell_wave_period, 'с', 1));
    setText('buoy_swell_wave_height', formatValue(buoy.swell_wave_height, 'м', 2));
    setText('buoy_mean_wave_period', formatValue(buoy.mean_wave_period, 'с', 1));
    setText('buoy_mean_wave_height', formatValue(buoy.mean_wave_height, 'м', 2));
    setText('buoy_max_wave_period', formatValue(buoy.max_wave_period, 'с', 1));
    setText('buoy_max_wave_height', formatValue(buoy.max_wave_height, 'м', 2));
    setText('buoy_one_tenth_wave_period', formatValue(buoy.one_tenth_wave_period, 'с', 1));
    setText('buoy_one_tenth_wave_height', formatValue(buoy.one_tenth_wave_height, 'м', 2));
    setText('buoy_one_third_wave_period', formatValue(buoy.one_third_wave_period, 'с', 1));
    setText('buoy_one_third_wave_height', formatValue(buoy.one_third_wave_height, 'м', 2));

    setText('hydro_status', data.buoy.status);
    setText('hydro_wave', formatValue(data.buoy.wave_height, 'м', 2));
    setText('hydro_temp', formatValue(data.buoy.water_temp, '°C', 1));
    setText('hydro_battery', formatValue(data.buoy.battery, '%', 0));
    setText('hydro_note', data.buoy.note);

    const tc1 = wt;
    const tc2 = wt - 0.4;
    const tc3 = wt - 0.8;
    const tc4 = wt - 1.2;
    const tcAvg = (tc1 + tc2 + tc3 + tc4) / 4;
    setText('tc_1', formatValue(tc1, '°C', 1));
    setText('tc_2', formatValue(tc2, '°C', 1));
    setText('tc_3', formatValue(tc3, '°C', 1));
    setText('tc_4', formatValue(tc4, '°C', 1));
    setText('tc_avg', formatValue(tcAvg, '°C', 1));
    setText('tc_status', data.system_status);

    fillGps(data.gps);

    logPressureTrendAndWindRosePayload(data, {
      mainApp,
      mainTrue,
      boardLeftData,
      boardRightData,
      sensor1,
      sensor2,
      mainWindApp,
      mainWindTrue
    });

    drawWindDiagram('windSvgApparentMain', mainWindApp.speed, mainWindApp.direction, mainWindApp.ship_angle, mainApp.sector_10min || mainApp.sector, mainApp.sector_2min);
    drawWindDiagram('windSvgTrueMain', mainWindTrue.speed, mainWindTrue.direction, mainWindTrue.ship_angle, mainTrue.sector_10min || mainTrue.sector, mainTrue.sector_2min);
    drawWindDiagram('windSvgSensor1', sensor1.speed, sensor1.direction, sensor1.ship_angle, boardLeftData.sector_10min || boardLeftData.sector, boardLeftData.sector_2min);
    drawWindDiagram('windSvgSensor2', sensor2.speed, sensor2.direction, sensor2.ship_angle, boardRightData.sector_10min || boardRightData.sector, boardRightData.sector_2min);
    draw3DWindScene('wind3dSvg', sensor1, sensor2, data.wind.vector3d || {x:0,y:0,z:0});
    drawLineChart('pressureTrendSvgMain', (data.main && data.main.pressure_trend_history) || (data.wind && data.wind.pressure_trend_history) || [], '#c27c1a');

    if(!kn01StateInitialized) fillKnDefaultsFromCurrentState();
    requestAnimationFrame(fitActivePage);
  }catch(err){
    technicalLog('error', 'refreshData error:', err);
  }
}

function formatBytes(size){
  if(size === null || size === undefined || size === '') return '—';
  return new Intl.NumberFormat('ru-RU').format(size);
}

function updateCameraStats() {
  fetch('/api/camera/status')
    .then(res => res.json())
    .then(data => {
      const stats = document.getElementById('cameraStats');
      if (stats) {
        stats.innerHTML = `
          <span>Разрешение: ${data.width || 0}x${data.height || 0}</span>
          <span>FPS: ${data.fps || 0}</span>
          <span>Запись: ${data.recording ? 'Активна' : 'Нет'}</span>
          <span id="recordingTimer"></span>
        `;
      }

      if (data.recording && data.recording_remaining > 0) {
        const remaining = data.recording_remaining;
        const minutes = Math.floor(remaining / 60);
        const seconds = Math.floor(remaining % 60);
        const timerHtml = `Осталось: ${minutes}:${seconds.toString().padStart(2, '0')}`;
        const newTimerSpan = document.getElementById('recordingTimer');
        if (newTimerSpan) newTimerSpan.innerHTML = timerHtml;
        const timerInfo = document.getElementById('recordingTimerInfo');
        if (timerInfo) timerInfo.innerHTML = timerHtml;
      } else if (data.recording && data.recording_remaining === 0) {
        const timerHtml = 'Бесконечная запись';
        const newTimerSpan = document.getElementById('recordingTimer');
        if (newTimerSpan) newTimerSpan.innerHTML = timerHtml;
        const timerInfo = document.getElementById('recordingTimerInfo');
        if (timerInfo) timerInfo.innerHTML = timerHtml;
      } else {
        const newTimerSpan = document.getElementById('recordingTimer');
        if (newTimerSpan) newTimerSpan.innerHTML = '';
        const timerInfo = document.getElementById('recordingTimerInfo');
        if (timerInfo) timerInfo.innerHTML = '';
      }

      const statusDiv = document.getElementById('cameraStatus');
      const connectBtn = document.getElementById('cameraConnectBtn');
      const disconnectBtn = document.getElementById('cameraDisconnectBtn');
      const recordBtn = document.getElementById('cameraRecordBtn');
      const stopRecordBtn = document.getElementById('cameraStopRecordBtn');
      const snapshotBtn = document.getElementById('cameraSnapshotBtn');
      const durationSelect = document.getElementById('recordingDuration');
      const applyDurationBtn = document.querySelector('button[onclick="applyRecordingDuration()"]');

      if (data.connected) {
        statusDiv.className = 'camera-status status-connected';
        statusDiv.innerHTML = 'Статус: Подключено ✓';
        connectBtn.disabled = true;
        disconnectBtn.disabled = false;
        snapshotBtn.disabled = false;
        if (data.recording) {
          recordBtn.disabled = true;
          stopRecordBtn.disabled = false;
        } else {
          recordBtn.disabled = false;
          stopRecordBtn.disabled = true;
        }
        if (durationSelect) durationSelect.disabled = data.recording;
        if (applyDurationBtn) applyDurationBtn.disabled = data.recording;
      } else {
        statusDiv.className = 'camera-status status-disconnected';
        statusDiv.innerHTML = 'Статус: Не подключено';
        connectBtn.disabled = false;
        disconnectBtn.disabled = true;
        recordBtn.disabled = true;
        stopRecordBtn.disabled = true;
        snapshotBtn.disabled = true;
        if (durationSelect) durationSelect.disabled = true;
        if (applyDurationBtn) applyDurationBtn.disabled = true;
      }
      requestAnimationFrame(fitActivePage);
    })
    .catch(err => technicalLog('error', 'Error fetching camera status:', err));
}

function updateCameraLogs() {
  fetch('/api/camera/logs')
    .then(res => res.json())
    .then(logs => {
      const logContainer = document.getElementById('cameraLog');
      if (logContainer && logs && logs.length) {
        logContainer.innerHTML = logs.slice(-10).map(log => 
          `<div class="camera-log-entry log-${log.level.toLowerCase()}">[${log.timestamp}] ${log.level}: ${log.message}</div>`
        ).join('');
        logContainer.scrollTop = logContainer.scrollHeight;
      }
      requestAnimationFrame(fitActivePage);
    })
    .catch(err => technicalLog('error', 'Error fetching camera logs:', err));
}

function connectCamera() {
  const connectBtn = document.getElementById('cameraConnectBtn');
  connectBtn.disabled = true;
  fetch('/api/camera/connect', { method: 'POST' })
    .then(res => res.json())
    .then(data => {
      if (data.success) {
        document.getElementById('videoStream').src = '/api/camera/stream?_=' + Date.now();
        setTimeout(() => { updateCameraStats(); updateCameraLogs(); }, 500);
      } else {
        alert('Ошибка подключения: ' + data.message);
        connectBtn.disabled = false;
      }
    })
    .catch(err => {
      alert('Ошибка: ' + err);
      connectBtn.disabled = false;
    });
}

function disconnectCamera() {
  fetch('/api/camera/disconnect', { method: 'POST' })
    .then(res => res.json())
    .then(() => {
      document.getElementById('videoStream').src = '';
      setTimeout(() => { updateCameraStats(); updateCameraLogs(); }, 500);
    })
    .catch(err => technicalLog('error', 'Error:', err));
}

function takeSnapshot() {
  const snapshotBtn = document.getElementById('cameraSnapshotBtn');
  snapshotBtn.disabled = true;
  fetch('/api/camera/snapshot', { method: 'POST' })
    .then(res => res.json())
    .then(data => {
      if (data.success) {
        alert(`✅ Снимок сохранен!\nФайл: ${data.filename}`);
        updateCameraLogs();
      } else {
        alert('❌ Ошибка: ' + data.message);
      }
      snapshotBtn.disabled = false;
    })
    .catch(err => {
      alert('❌ Ошибка: ' + err);
      snapshotBtn.disabled = false;
    });
}

setInterval(updateCameraStats, 1000);
setInterval(updateCameraLogs, 5000);

function startRecording() {
  fetch('/api/camera/status')
    .then(res => res.json())
    .then(data => {
      if (!data.connected) return alert('❌ Камера не подключена!');
      if (data.recording) return alert('❌ Запись уже идет!');
      const duration = parseInt(document.getElementById('recordingDuration').value, 10);
      const recordBtn = document.getElementById('cameraRecordBtn');
      recordBtn.disabled = true;
      fetch('/api/camera/recording/start', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ duration })
      })
      .then(res => res.json())
      .then(data => {
        if (data.success) {
          const durationText = duration === 0 ? 'бесконечно' : `${duration / 60} минут`;
          alert(`✅ Запись начата!\nДлительность: ${durationText}\nФайл: ${data.filename}`);
          setTimeout(() => { updateCameraStats(); updateCameraLogs(); }, 500);
        } else {
          alert('❌ Ошибка: ' + data.message);
          recordBtn.disabled = false;
        }
      })
      .catch(err => {
        alert('❌ Ошибка: ' + err);
        recordBtn.disabled = false;
      });
    })
    .catch(err => technicalLog('error', 'Error:', err));
}

function stopRecording() {
  fetch('/api/camera/status')
    .then(res => res.json())
    .then(data => {
      if (!data.recording) return alert('❌ Запись не активна!');
      const stopBtn = document.getElementById('cameraStopRecordBtn');
      stopBtn.disabled = true;
      fetch('/api/camera/recording/stop', { method: 'POST' })
        .then(res => res.json())
        .then(data => {
          if (data.success) {
            alert(`✅ Запись остановлена!\nФайл: ${data.filename}`);
            setTimeout(() => { updateCameraStats(); updateCameraLogs(); }, 500);
          } else {
            alert('❌ Ошибка: ' + data.message);
            stopBtn.disabled = false;
          }
        })
        .catch(err => {
          alert('❌ Ошибка: ' + err);
          stopBtn.disabled = false;
        });
    })
    .catch(err => technicalLog('error', 'Error:', err));
}

function applyRecordingDuration() {
  fetch('/api/camera/status')
    .then(res => res.json())
    .then(data => {
      if (data.recording) return alert('❌ Нельзя изменить длительность во время записи!');
      const duration = parseInt(document.getElementById('recordingDuration').value, 10);
      fetch('/api/camera/recording/duration', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ duration })
      })
      .then(res => res.json())
      .then(data => {
        if (data.success) {
          const durationText = duration === 0 ? 'бесконечно' : `${duration / 60} минут`;
          alert(`✅ Длительность записи установлена: ${durationText}`);
        } else {
          alert('❌ Ошибка: ' + data.message);
        }
      })
      .catch(err => alert('❌ Ошибка: ' + err));
    })
    .catch(err => technicalLog('error', 'Error:', err));
}

function logEscapeHtml(value){
  return String(value ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;')
    .replaceAll("'", '&#039;');
}

function setLogPreviewPlaceholder(text){
  const preview = document.getElementById('logPreviewContent');
  const meta = document.getElementById('logPreviewMeta');
  const warning = document.getElementById('logPreviewWarning');
  if(preview) preview.textContent = text || 'Выберите файл в списке слева, чтобы посмотреть его содержимое.';
  if(meta) meta.textContent = selectedLogPath ? selectedLogPath : 'Файл не выбран';
  if(warning) warning.innerHTML = '';
}

function renderLogsBreadcrumbs(items, currentDir){
  const container = document.getElementById('logsBreadcrumbs');
  if(!container) return;
  container.innerHTML = '';
  (items || []).forEach((item, index) => {
    const btn = document.createElement('button');
    btn.className = 'logs-crumb' + (item.relative_path === currentDir ? ' active' : '');
    btn.textContent = item.name;
    btn.onclick = () => loadLogs(item.relative_path || '');
    container.appendChild(btn);
    if(index < items.length - 1){
      const sep = document.createElement('span');
      sep.textContent = '›';
      sep.style.color = '#7a8694';
      sep.style.alignSelf = 'center';
      container.appendChild(sep);
    }
  });
}

function renderLogFolders(folders){
  const container = document.getElementById('logsFolders');
  if(!container) return;
  container.innerHTML = '';
  if(!folders || !folders.length){
    container.innerHTML = '<div class="logs-empty">В текущей папке нет вложенных папок.</div>';
    return;
  }
  folders.forEach(folder => {
    const card = document.createElement('button');
    card.className = 'logs-folder-card';
    card.onclick = () => loadLogs(folder.relative_path);
    card.innerHTML = `
      <div class="logs-folder-name">📁 ${logEscapeHtml(folder.name)}</div>
      <div class="logs-folder-meta">Элементов: ${formatBytes(folder.children_count)}</div>
      <div class="logs-folder-meta">Изменена: ${logEscapeHtml(folder.modified)}</div>
    `;
    container.appendChild(card);
  });
}

function renderLogsEntries(items){
  const body = document.getElementById('logsTableBody');
  if(!body) return;
  body.innerHTML = '';
  if(!items || !items.length){
    const tr = document.createElement('tr');
    tr.innerHTML = '<td colspan="4"><div class="logs-empty">В этой папке нет файлов и вложенных папок.</div></td>';
    body.appendChild(tr);
    requestAnimationFrame(fitActivePage);
    return;
  }
  items.forEach(item => {
    const isFolder = item.kind === 'folder';
    const tr = document.createElement('tr');
    tr.className = 'logs-row' + (!isFolder && selectedLogPath === item.relative_path ? ' selected' : '');
    tr.onclick = () => {
      if(isFolder){
        loadLogs(item.relative_path);
      }else{
        selectLog(item.relative_path);
      }
    };
    const typeLabel = isFolder ? 'Папка' : 'Файл';
    const sizeLabel = isFolder ? `${formatBytes(item.children_count)} эл.` : `${formatBytes(item.size)} байт`;
    const icon = isFolder ? '📁' : '📄';
    tr.innerHTML = `
      <td><button class="logs-name-btn" type="button">${icon} ${logEscapeHtml(item.name)}</button></td>
      <td>${typeLabel}</td>
      <td>${sizeLabel}</td>
      <td>${logEscapeHtml(item.modified || '—')}</td>
    `;
    body.appendChild(tr);
  });
  requestAnimationFrame(fitActivePage);
}

function renderLogsFiles(items){
  renderLogsEntries(items);
}

async function loadLogPreview(relPath){
  const preview = document.getElementById('logPreviewContent');
  const meta = document.getElementById('logPreviewMeta');
  const warning = document.getElementById('logPreviewWarning');
  if(!preview) return;

  preview.textContent = 'Загрузка содержимого файла...';
  if(meta) meta.textContent = relPath || 'Файл не выбран';
  if(warning) warning.innerHTML = '';

  try{
    const resp = await fetch(`/api/logs/read?file=${encodeURIComponent(relPath)}&limit=300000`, {cache:'no-store'});
    const data = await resp.json();
    if(!resp.ok || data.error){
      preview.textContent = data.error || 'Не удалось прочитать файл.';
      return;
    }

    selectedLogPath = data.relative_path || relPath;
    setText('selectedLogFile', selectedLogPath || 'не выбран');
    if(meta){
      meta.textContent = `${data.relative_path} · ${formatBytes(data.size)} байт · изменён ${data.modified}`;
    }
    if(warning){
      warning.innerHTML = data.truncated
        ? `<div class="logs-warning">Файл большой, показаны последние ${formatBytes(data.shown_bytes)} байт.</div>`
        : '';
    }
    preview.textContent = data.content || '(файл пустой)';
    renderLogsEntries(window.lastLogEntries || []);
    requestAnimationFrame(fitActivePage);
  }catch(err){
    technicalLog('error', 'loadLogPreview error:', err);
    preview.textContent = 'Ошибка чтения файла.';
  }
}

function selectLog(relPath){
  selectedLogPath = relPath;
  setText('selectedLogFile', relPath || 'не выбран');
  renderLogsEntries(window.lastLogEntries || []);
  loadLogPreview(relPath);
}

function reloadSelectedLogPreview(){
  if(!selectedLogPath) return alert('Сначала выбери файл.');
  loadLogPreview(selectedLogPath);
}

function openParentDir(){
  if(currentLogsParentDir === null || currentLogsParentDir === undefined) return;
  loadLogs(currentLogsParentDir || '');
}

async function loadLogs(relDir = currentLogsDir || ''){
  try{
    const resp = await fetch(`/api/logs?dir=${encodeURIComponent(relDir || '')}`, {cache:'no-store'});
    const data = await resp.json();
    if(!resp.ok || data.error){
      throw new Error(data.error || 'Не удалось загрузить список логов');
    }
    setText('logsDirLabel', data.directory);
    setText('currentLogsFolder', data.display_name || 'logs');
    currentLogsDir = data.current_dir || '';
    currentLogsParentDir = data.parent_dir ?? null;

    if(selectedLogPath && !(data.files || []).some(item => item.relative_path === selectedLogPath)){
      selectedLogPath = null;
      setText('selectedLogFile', 'не выбран');
      setLogPreviewPlaceholder('Выберите файл в списке слева, чтобы посмотреть его содержимое.');
    }

    window.lastLogFiles = data.files || [];
    window.lastLogEntries = data.entries || data.files || [];
    renderLogsBreadcrumbs(data.breadcrumbs || [], currentLogsDir);
    renderLogFolders(data.folders || []);
    renderLogsEntries(window.lastLogEntries);
  }catch(err){
    technicalLog('error', 'loadLogs error:', err);
    setLogPreviewPlaceholder('Ошибка загрузки содержимого папки логов.');
  }
}

function downloadSelected(){
  if(!selectedLogPath) return alert('Сначала выбери файл.');
  const fmt = document.getElementById('downloadFormat').value;
  window.location.href = `/api/logs/download?file=${encodeURIComponent(selectedLogPath)}&format=${encodeURIComponent(fmt)}`;
}

function downloadSelectedAsTxt(){
  if(!selectedLogPath) return alert('Сначала выбери файл.');
  window.location.href = `/api/logs/download?file=${encodeURIComponent(selectedLogPath)}&format=txt`;
}

function downloadArchive(){
  window.location.href = '/api/logs/archive';
}

window.addEventListener('resize', () => requestAnimationFrame(fitActivePage));
document.addEventListener('DOMContentLoaded', () => {
  init3DWindInteractions();
  initKn01Tab();
  loadServerInfo();
  refreshData();
  loadLogs(currentLogsDir);
  updateCameraStats();
  requestAnimationFrame(fitActivePage);
});
setInterval(refreshData, 1000);
</script>

</body>
</html>'''

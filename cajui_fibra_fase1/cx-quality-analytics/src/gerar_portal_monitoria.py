"""
Builds the Cajuí QA corporate frontend (`dashboard/portal_monitoria.html`).

Codebase convention:
  - 100% English HTML IDs, CSS variables/classes, and JavaScript logic
  - Brazilian Portuguese reserved strictly for Cajuí Fibra & Móvel user-facing copy
  - Smart 2-mode Login (`Admin` vs `Agente`) with automatic server-side RBAC detection
"""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
OUTPUT_HTML = ROOT_DIR / "dashboard" / "portal_monitoria.html"

HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cajuí QA · Gestão de Monitoria &amp; Qualidade</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
:root{
  --sidebar-bg:#162221; --sidebar-hover:#223331;
  --brand-primary:#4FB3A9; --brand-dark:#2E8C83; --brand-tint:#E4F4F2;
  --brand-accent:#C9A27A; --brand-accent-tint:#F7EFE6;
  --surface-bg:#F4F7F6; --bg:#F4F7F6; --card-bg:#FFFFFF; --bg-card:#FFFFFF; --border:#DCE5E3;
  --text-main:#1B2827; --text-muted:#5F7270;
  --success:#1B8755; --success-bg:#E4F6ED;
  --warning:#B9730B; --warning-bg:#FEF4E1;
  --danger:#C83A3A; --danger-bg:#FDEBEB;
  --ai-accent:#6D5BD0; --ai-bg:#F2EFFD;
  --radius:14px; --shadow:0 2px 10px rgba(22,34,33,.05);
}
*{box-sizing:border-box;margin:0;padding:0}
body{background:var(--surface-bg);color:var(--text-main);font-family:'Montserrat',sans-serif;font-size:13.5px;line-height:1.5;min-height:100vh}
button,input,select,textarea{font-family:'Montserrat',sans-serif}
.hidden{display:none!important}
.icon{width:17px;height:17px;stroke:currentColor;fill:none;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;flex-shrink:0}
.icon-sm{width:14px;height:14px}
.icon-lg{width:22px;height:22px}

/* ==================== LOGIN VIEW ==================== */
.login-shell{min-height:100vh;display:grid;grid-template-columns:1.05fr 1fr;background:#fff}
@media(max-width:920px){.login-shell{grid-template-columns:1fr}.login-aside{display:none}}
.login-aside{background:linear-gradient(155deg,#14201F 0%,#1F3331 55%,#274542 100%);color:#F1EEE8;padding:48px 52px;display:flex;flex-direction:column;justify-content:space-between}
.login-aside h1{font-family:'Archivo Black',sans-serif;font-size:32px;line-height:1.18;margin:28px 0 14px;color:#fff}
.login-aside p{color:#C3D8D5;font-size:14px;max-width:440px}
.login-highlights{display:grid;gap:12px;margin-top:28px;max-width:440px}
.highlight-card{display:flex;align-items:flex-start;gap:12px;background:rgba(255,255,255,.05);border:1px solid rgba(79,179,169,.22);padding:12px 14px;border-radius:12px;font-size:12.5px;color:#DFECEA}
.highlight-card svg{color:var(--brand-primary);margin-top:2px}
.login-main{display:flex;align-items:center;justify-content:center;padding:36px 28px;background:var(--surface-bg)}
.login-card{width:100%;max-width:420px;background:#fff;border:1px solid var(--border);border-radius:20px;padding:32px 30px;box-shadow:0 12px 32px rgba(22,34,33,.08)}
.login-card h2{font-family:'Archivo Black',sans-serif;font-size:21px;color:var(--sidebar-bg);margin-bottom:4px}
.login-card .subtitle{font-size:12.5px;color:var(--text-muted);margin-bottom:20px}
.portal-switch{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-bottom:18px;background:#F2F6F5;padding:5px;border-radius:12px;border:1px solid var(--border)}
.portal-option{border:0;background:transparent;color:var(--text-muted);border-radius:9px;padding:10px 12px;font-size:12.5px;font-weight:700;cursor:pointer;display:flex;align-items:center;justify-content:center;gap:8px;transition:.15s}
.portal-option.active{background:#fff;color:var(--brand-dark);box-shadow:0 2px 8px rgba(22,34,33,.08)}
.field{margin-bottom:14px}
.field label{display:flex;align-items:center;justify-content:space-between;font-size:11.5px;font-weight:700;color:var(--text-muted);margin-bottom:5px;text-transform:uppercase;letter-spacing:.04em}
.field input,.field select,.field textarea{width:100%;padding:10px 12px;border:1.5px solid #CEDAD8;border-radius:10px;font-size:13px;color:var(--text-main);background:#fff;transition:.15s}
.field input:focus,.field select:focus,.field textarea:focus{outline:none;border-color:var(--brand-dark);box-shadow:0 0 0 3px rgba(79,179,169,.18)}
.captcha-row{display:flex;gap:10px;align-items:center}
.captcha-display{background:#162221;color:var(--brand-primary);font-family:'Archivo Black',sans-serif;letter-spacing:3px;font-size:18px;padding:9px 14px;border-radius:10px;user-select:none;min-width:118px;text-align:center;border:1px dashed var(--brand-primary)}

/* ==================== WEBSITE SHELL & TRUE GLASSMORPHIC TRANSLUCENT NAVBAR (TRANSLUCENT-TB STYLE) ==================== */
.app-shell{display:flex;flex-direction:column;min-height:100vh;padding-top:64px;transition:padding-top .25s ease}
body.topbar-autohide .app-shell{padding-top:14px}
.top-hover-sensor{position:fixed;top:0;left:0;right:0;height:14px;z-index:62;display:none}
body.topbar-autohide .top-hover-sensor{display:block;background:linear-gradient(180deg,rgba(79,179,169,.28) 0%,rgba(79,179,169,0) 100%)}
.site-navbar{position:fixed;top:0;left:0;right:0;height:62px;z-index:65;background:linear-gradient(180deg,rgba(14,28,27,.46) 0%,rgba(14,28,27,.30) 100%);backdrop-filter:blur(26px) saturate(210%);-webkit-backdrop-filter:blur(26px) saturate(210%);border-bottom:1px solid rgba(255,255,255,.26);box-shadow:0 8px 32px rgba(10,18,17,.14),inset 0 1px 0 rgba(255,255,255,.20);display:flex;align-items:center;justify-content:space-between;padding:0 clamp(10px,1.8vw,32px);gap:10px;transition:transform .28s cubic-bezier(.4,0,.2,1),opacity .25s ease,background .2s ease}
body.topbar-solid .site-navbar{background:rgba(18,32,31,.76);backdrop-filter:blur(18px) saturate(160%);-webkit-backdrop-filter:blur(18px) saturate(160%)}
body.dark-mode .site-navbar{background:linear-gradient(180deg,rgba(10,20,19,.52) 0%,rgba(10,20,19,.34) 100%);border-bottom-color:rgba(79,179,169,.28)}
body.topbar-autohide .site-navbar{transform:translateY(calc(-100% + 7px));opacity:.48}
body.topbar-autohide .site-navbar:hover,body.topbar-autohide .site-navbar.revealed,body.topbar-autohide .top-hover-sensor:hover + .site-navbar{transform:translateY(0);opacity:1;background:linear-gradient(180deg,rgba(14,28,27,.58) 0%,rgba(14,28,27,.42) 100%)}
.nav-brand{display:flex;align-items:center;gap:8px;cursor:pointer;flex-shrink:0;text-decoration:none;filter:drop-shadow(0 1px 4px rgba(0,0,0,.35))}
.nav-brand svg{height:30px;width:auto;display:block}
.nav-brand-tag{font-size:10px;text-transform:uppercase;letter-spacing:.13em;color:#C6FFF8;font-weight:700;padding:2px 7px;border-radius:999px;background:rgba(16,32,30,.42);border:1px solid rgba(168,245,236,.35);white-space:nowrap}
.top-nav-menu{display:flex;align-items:center;gap:4px;flex:1 1 auto;justify-content:center;min-width:0}
.top-nav-item{position:relative;flex-shrink:0}
.top-nav-link{position:relative;display:inline-flex;align-items:center;justify-content:center;gap:6px;padding:7px 11px;border-radius:11px;border:1px solid rgba(255,255,255,.10);background:rgba(12,24,23,.26);color:#F3FBFA;font-size:12.5px;font-weight:600;cursor:pointer;white-space:nowrap;text-shadow:0 1px 3px rgba(0,0,0,.42);transition:.16s}
.top-nav-link:hover{background:rgba(255,255,255,.20);border-color:rgba(255,255,255,.32);color:#fff}
.top-nav-link.active{background:rgba(46,140,131,.58);color:#fff;border-color:rgba(168,245,236,.58);box-shadow:0 2px 12px rgba(46,140,131,.28)}
.nav-label{display:inline}
.nav-caret{font-size:10px;opacity:.85}
.nav-badge{background:var(--brand-accent);color:#162221;font-size:10px;font-weight:700;padding:1px 6px;border-radius:999px;text-shadow:none}
.nav-dropdown{position:absolute;top:calc(100% + 7px);left:0;min-width:235px;background:rgba(16,28,27,.86);backdrop-filter:blur(24px) saturate(180%);-webkit-backdrop-filter:blur(24px) saturate(180%);border:1px solid rgba(255,255,255,.22);border-radius:14px;padding:6px;box-shadow:0 18px 42px rgba(0,0,0,.36);display:none;flex-direction:column;gap:2px;z-index:85}
.top-nav-item:hover .nav-dropdown,.top-nav-item:focus-within .nav-dropdown{display:flex}
.nav-drop-btn{display:flex;align-items:center;gap:9px;padding:9px 11px;border-radius:9px;border:0;background:transparent;color:#E8F6F4;font-size:12.5px;font-weight:600;cursor:pointer;text-align:left;width:100%;transition:.14s}
.nav-drop-btn:hover{background:rgba(79,179,169,.26);color:#fff}
.nav-drop-btn.active{background:var(--brand-primary);color:#12201F}
.nav-right{display:flex;align-items:center;gap:6px;flex-shrink:0}
.nav-icon-btn{display:inline-flex;align-items:center;justify-content:center;gap:5px;padding:6px 9px;border-radius:10px;border:1px solid rgba(255,255,255,.22);background:rgba(12,24,23,.30);color:#F3FBFA;font-size:11.5px;font-weight:700;cursor:pointer;text-shadow:0 1px 3px rgba(0,0,0,.38);transition:.15s;white-space:nowrap}
.nav-icon-btn:hover{background:rgba(79,179,169,.36);border-color:rgba(168,245,236,.58);color:#fff}
.nav-icon-btn.active-pin{background:rgba(46,140,131,.55);border-color:rgba(168,245,236,.65);color:#fff}
.nav-lang-select{border:1px solid rgba(255,255,255,.22);background:rgba(12,24,23,.32);color:#F3FBFA;font-size:11.5px;font-weight:700;border-radius:10px;padding:5px 6px;cursor:pointer;outline:none}
.nav-lang-select option{background:#162221;color:#fff}
.profile-pill{display:inline-flex;align-items:center;gap:7px;padding:3px 10px 3px 4px;border-radius:999px;border:1px solid rgba(255,255,255,.28);background:rgba(12,24,23,.34);color:#fff;cursor:pointer;transition:.15s}
.profile-pill:hover{background:rgba(79,179,169,.38)}
.avatar-circle{width:30px;height:30px;border-radius:999px;background:var(--brand-primary);color:#12201F;font-family:'Archivo Black',sans-serif;font-size:12px;display:inline-flex;align-items:center;justify-content:center;overflow:hidden;flex-shrink:0;border:1.5px solid rgba(255,255,255,.55)}
.avatar-circle img{width:100%;height:100%;object-fit:cover}
.profile-pill-meta{text-align:left;line-height:1.15;max-width:124px}
.profile-pill-meta strong{display:block;font-size:11.5px;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-shadow:0 1px 3px rgba(0,0,0,.4)}
.profile-pill-meta small{display:block;font-size:9.5px;color:#FFE5C4;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}

/* Progressive Responsive Collapse: ZERO overlap at any window width! */
@media(max-width:1460px){
  .nav-brand-tag{display:none}
  .top-nav-link{padding:7px 9px;font-size:12px;gap:5px}
  .profile-pill-meta{max-width:96px}
}
@media(max-width:1300px){
  #themeToggleLabel,#soundToggleLabel,.profile-pill-meta{display:none}
  .profile-pill{padding:3px}
  .nav-icon-btn{padding:7px}
  .top-nav-link{padding:7px 8px;font-size:11.5px}
}
@media(max-width:1140px){
  .site-navbar{padding:0 10px;gap:6px}
  .nav-brand svg{height:24px}
  .top-nav-link{width:38px;height:38px;padding:0;border-radius:11px}
  .top-nav-link .nav-label,.top-nav-link .nav-caret{display:none}
  .top-nav-link .nav-badge{position:absolute;top:-4px;right:-4px;padding:1px 4px;font-size:9px;min-width:16px;text-align:center}
  .top-nav-link[data-tip]:hover::after{content:attr(data-tip);position:absolute;top:calc(100% + 9px);left:50%;transform:translateX(-50%);background:rgba(16,28,27,.94);color:#fff;font-size:11px;font-weight:600;padding:4px 9px;border-radius:8px;white-space:nowrap;pointer-events:none;border:1px solid rgba(79,179,169,.45);box-shadow:0 6px 18px rgba(0,0,0,.28);z-index:95}
  .nav-lang-select{padding:5px 4px;font-size:10.5px}
}
@media(max-width:740px){
  .nav-brand svg{height:20px}
  .top-nav-menu{gap:2px}
  .top-nav-link{width:33px;height:33px}
  .nav-right{gap:4px}
  .nav-icon-btn{padding:6px}
}

/* ==================== POWER BI INTERACTIVE ANALYTICS & QA CALIBRATION ==================== */
.pbi-tooltip{position:fixed;z-index:200;pointer-events:none;background:rgba(15,24,23,.95);backdrop-filter:blur(12px);color:#F3FBFA;border:1px solid rgba(79,179,169,.48);border-radius:11px;padding:9px 12px;font-size:12px;line-height:1.45;box-shadow:0 12px 32px rgba(0,0,0,.36);max-width:290px;opacity:0;transform:translateY(4px);transition:opacity .12s ease,transform .12s ease}
.pbi-tooltip.visible{opacity:1;transform:translateY(0)}
.pbi-tooltip strong{color:#8CEBE0;display:block;margin-bottom:2px;font-size:12.5px}
.pbi-slicer-ribbon{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;background:linear-gradient(135deg,#132120 0%,#1E3533 100%);color:#fff;padding:12px 16px;border-radius:14px;margin-bottom:14px;border:1px solid rgba(79,179,169,.28)}
.pbi-chip-bar{display:flex;align-items:center;gap:6px;flex-wrap:wrap}
.pbi-chip{display:inline-flex;align-items:center;gap:5px;padding:5px 10px;border-radius:999px;font-size:11.5px;font-weight:700;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.09);color:#E5F4F2;cursor:pointer;transition:.14s}
.pbi-chip:hover{background:rgba(79,179,169,.28);border-color:rgba(168,245,236,.5)}
.pbi-chip.active{background:var(--brand-primary);color:#11201F;border-color:#A8F5EC}
.pbi-chip.active-gold{background:#F1C14B;color:#221703;border-color:#FDE68A}
.pbi-chip.active-red{background:#E05252;color:#fff;border-color:#FCA5A5}
.pbi-interactive-slice{cursor:pointer;transition:stroke-width .16s ease,opacity .16s ease,filter .16s ease}
.pbi-interactive-slice:hover{stroke-width:31;filter:brightness(1.12)}
.pbi-interactive-slice.selected{stroke-width:32;filter:drop-shadow(0 0 6px rgba(79,179,169,.75))}
.pie-legend-row.clickable{cursor:pointer;padding:3px 6px;border-radius:7px;transition:.12s}
.pie-legend-row.clickable:hover{background:var(--brand-tint)}
.pie-legend-row.clickable.active-flt{background:rgba(46,140,131,.18);outline:1px solid var(--brand-dark)}
.pbi-bullet-track{height:6px;background:rgba(128,150,148,.22);border-radius:999px;overflow:hidden;margin-top:8px;position:relative}
.pbi-bullet-fill{height:100%;border-radius:999px;transition:width .35s ease}
.pbi-scatter-dot{cursor:pointer;transition:r .14s ease,opacity .14s ease}
.pbi-scatter-dot:hover{opacity:1!important;stroke:#fff;stroke-width:2.2}
.cal-tabs{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}
.cal-tab-btn{display:inline-flex;align-items:center;gap:7px;padding:9px 15px;border-radius:11px;border:1.5px solid var(--border);background:#fff;color:var(--text-main);font-size:12.5px;font-weight:700;cursor:pointer;transition:.15s}
.cal-tab-btn:hover{border-color:var(--brand-dark);color:var(--brand-dark)}
.cal-tab-btn.active{background:var(--sidebar-bg);color:#fff;border-color:var(--sidebar-bg)}
body.dark-mode .cal-tab-btn{background:#182625;color:#DCEAE8}
body.dark-mode .cal-tab-btn.active{background:var(--brand-primary);color:#11201F;border-color:var(--brand-primary)}
.cal-heatmap-cell{text-align:center;font-weight:700;font-size:11.5px;border-radius:6px;padding:5px 7px}
.cal-hm-hit{background:#DEF7EC;color:#0E6245}
.cal-hm-miss{background:#FDE8E8;color:#A82424}
.cal-hm-na{background:#F1F5F4;color:#6E8280}
body.dark-mode .cal-hm-hit{background:rgba(27,135,85,.28);color:#7CE6B2}
body.dark-mode .cal-hm-miss{background:rgba(200,58,58,.28);color:#FFA6A6}
body.dark-mode .cal-hm-na{background:rgba(255,255,255,.06);color:#8BA4A1}
.cal-schedule-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px}
.cal-sched-card{border:1px solid var(--border);border-top:4px solid var(--brand-dark);border-radius:13px;padding:15px;background:#fff;box-shadow:var(--shadow)}
body.dark-mode .cal-sched-card{background:#172423}

.main-column{display:flex;flex-direction:column;min-width:0;flex:1}
.sub-header{background:rgba(255,255,255,.92);backdrop-filter:blur(8px);border-bottom:1px solid var(--border);padding:12px clamp(18px,2.2vw,38px);display:flex;align-items:center;justify-content:space-between;gap:14px;flex-wrap:wrap}
.sub-header h1{font-family:'Archivo Black',sans-serif;font-size:18px;color:var(--sidebar-bg);display:flex;align-items:center;gap:9px}
.topbar-actions{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
.stopwatch-pill{display:inline-flex;align-items:center;gap:7px;background:#162221;border:1px solid var(--brand-primary);color:var(--brand-primary);padding:5px 12px;border-radius:999px;font-weight:700;font-size:12.5px;font-variant-numeric:tabular-nums}
.above-target-pill{display:inline-flex;align-items:center;gap:6px;background:#FFFBF0;border:1.5px solid #E5B94C;color:#996500;padding:6px 13px;border-radius:999px;font-size:12px;font-weight:700;cursor:pointer;transition:.15s}
.above-target-pill.active{background:linear-gradient(135deg,#D99A18,#F1C14B);color:#1E1603;border-color:#C5880A;box-shadow:0 3px 12px rgba(217,154,24,.30)}
.badge-gold{background:#FEF3C7;color:#92400E;border:1px solid #F59E0B}
.main-content{padding:22px clamp(18px,2.2vw,38px) 64px;max-width:none;width:100%;margin:0}

/* ==================== CHARTS, PARETO & ANALYTICS ==================== */
.filter-bar{background:#fff;border:1px solid var(--border);border-radius:var(--radius);padding:14px 16px;margin-bottom:18px;display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px;align-items:end;box-shadow:var(--shadow)}
.filter-bar .field{margin:0}
.pie-card-body{display:grid;grid-template-columns:168px 1fr;gap:16px;align-items:center}
@media(max-width:560px){.pie-card-body{grid-template-columns:1fr;justify-items:center}}
.pie-legend{display:grid;gap:6px;max-height:190px;overflow-y:auto;width:100%}
.pie-legend-row{display:flex;align-items:center;gap:8px;font-size:12px}
.pie-dot{width:10px;height:10px;border-radius:3px;flex-shrink:0}
.pie-legend-name{flex:1;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;color:var(--text-main);font-weight:500}
.pie-legend-val{font-weight:700;color:var(--sidebar-bg);white-space:nowrap}
.pareto-row{display:grid;grid-template-columns:1fr 140px 66px;gap:10px;align-items:center;padding:8px 0;border-bottom:1px dashed var(--border);font-size:12px}
.pareto-row:last-child{border-bottom:0}
.pareto-bar-track{height:10px;background:#EBF2F0;border-radius:999px;overflow:hidden;position:relative}
.pareto-bar-fill{height:100%;border-radius:999px;background:linear-gradient(90deg,#2E8C83,#4FB3A9)}
.pareto-bar-fill.vital{background:linear-gradient(90deg,#C83A3A,#E06D53)}
.quad-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin-top:10px}
.quad-box{border-radius:11px;padding:12px 14px;border:1px solid var(--border)}
.quad-box b{display:block;font-family:'Archivo Black',sans-serif;font-size:22px;margin:2px 0}
.quad-box small{font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.04em}
.quad-box p{font-size:11.5px;color:var(--text-muted);margin-top:2px}
.progress-bar-bg{height:8px;background:#E6EFED;border-radius:999px;overflow:hidden;min-width:80px}
.progress-bar-fill{height:100%;background:var(--brand-dark);border-radius:999px}
.avatar-upload-box{display:flex;align-items:center;gap:18px;flex-wrap:wrap;padding:16px;border-radius:14px;background:var(--brand-tint);border:1px dashed var(--brand-dark);margin-bottom:16px}
.avatar-xl{width:84px;height:84px;border-radius:999px;background:var(--sidebar-bg);color:var(--brand-primary);font-family:'Archivo Black',sans-serif;font-size:28px;display:flex;align-items:center;justify-content:center;overflow:hidden;border:3px solid #fff;box-shadow:0 4px 14px rgba(0,0,0,.14);flex-shrink:0}
.avatar-xl img{width:100%;height:100%;object-fit:cover}
.switch-card{display:flex;align-items:center;justify-content:space-between;gap:14px;padding:14px 16px;border-radius:12px;border:1.5px solid var(--border);background:#FAFDFC;margin-bottom:12px}
.switch-card input[type=checkbox]{width:20px;height:20px;accent-color:var(--brand-dark);cursor:pointer;flex-shrink:0}

/* ==================== COMPONENTS ==================== */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:7px;padding:9px 16px;border-radius:10px;border:0;background:var(--brand-dark);color:#fff;font-size:12.5px;font-weight:700;cursor:pointer;transition:.15s}
.btn:hover{background:#23736B}
.btn-secondary{background:#fff;color:var(--brand-dark);border:1.5px solid var(--brand-dark)}
.btn-secondary:hover{background:var(--brand-tint)}
.btn-ghost{background:transparent;color:var(--text-muted);border:1px solid var(--border)}
.btn-ghost:hover{background:#EFF4F3;color:var(--text-main)}
.btn-danger{background:var(--danger-bg);color:var(--danger);border:1px solid #F2BEBE}
.btn-danger:hover{background:var(--danger);color:#fff}
.btn-ai{background:var(--ai-bg);color:var(--ai-accent);border:1px solid #D5CCF8;padding:6px 10px;font-size:11.5px}
.btn-ai:hover{background:var(--ai-accent);color:#fff}
.btn-sm{padding:6px 11px;font-size:11.5px;border-radius:8px}

.card{background:#fff;border:1px solid var(--border);border-radius:var(--radius);padding:20px;box-shadow:var(--shadow);margin-bottom:18px}
.card-header{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:16px;flex-wrap:wrap}
.card-header h2{font-size:15px;font-weight:700;color:var(--sidebar-bg);display:flex;align-items:center;gap:8px}
.stats-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px;margin-bottom:20px}
.stat-card{background:#fff;border:1px solid var(--border);border-radius:var(--radius);padding:16px 18px;display:flex;align-items:flex-start;justify-content:space-between;box-shadow:var(--shadow)}
.stat-card small{display:block;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:var(--text-muted)}
.stat-card b{display:block;font-family:'Archivo Black',sans-serif;font-size:26px;color:var(--sidebar-bg);margin-top:4px}
.stat-card span{font-size:11.5px;color:var(--text-muted)}
.stat-icon{width:38px;height:38px;border-radius:10px;background:var(--brand-tint);color:var(--brand-dark);display:flex;align-items:center;justify-content:center}

.grid-2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px}
.grid-3{display:grid;grid-template-columns:repeat(auto-fit,minmax(310px,1fr));gap:16px}
@media(max-width:980px){.grid-2,.grid-3{grid-template-columns:1fr}}

/* ==================== EVALUATION WIZARD ==================== */
.stepper{display:flex;gap:10px;margin-bottom:20px;flex-wrap:wrap}
.step-item{flex:1;min-width:190px;display:flex;align-items:center;gap:10px;padding:11px 14px;border-radius:12px;border:1.5px solid var(--border);background:#fff;color:var(--text-muted);font-weight:600;font-size:12.5px}
.step-num{width:24px;height:24px;border-radius:999px;background:#E6EEEC;color:var(--text-muted);display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:700}
.step-item.active{border-color:var(--brand-dark);background:var(--brand-tint);color:var(--sidebar-bg)}
.step-item.active .step-num{background:var(--brand-dark);color:#fff}
.step-item.done{border-color:var(--success);color:var(--success)}
.step-item.done .step-num{background:var(--success);color:#fff}

.scorecard-tile{border:1.5px solid var(--border);border-radius:14px;padding:18px;background:#fff;cursor:pointer;transition:.16s;display:flex;flex-direction:column;gap:10px}
.scorecard-tile:hover{border-color:var(--brand-dark);transform:translateY(-2px);box-shadow:0 8px 20px rgba(46,140,131,.10)}
.scorecard-tile h3{font-size:14.5px;color:var(--sidebar-bg)}
.scorecard-tile p{font-size:12px;color:var(--text-muted);flex:1}

.dropzone{border:2px dashed #A8CEC9;border-radius:14px;padding:24px;text-align:center;background:#F7FCFB;cursor:pointer;transition:.15s;position:relative;overflow:hidden}
.dropzone:hover,.dropzone.dragover{border-color:var(--brand-dark);background:var(--brand-tint)}
.dropzone.is-loading{border-style:solid;border-color:var(--brand-primary);background:var(--brand-tint);pointer-events:none}
.dropzone.is-error{border-color:var(--danger);background:var(--danger-bg)}
.dropzone strong{display:block;font-size:14px;color:var(--sidebar-bg);margin-top:8px}
.dropzone span{font-size:12px;color:var(--text-muted)}
.upload-loader{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:14px 10px}
.wave-bars{display:inline-flex;align-items:flex-end;gap:5px;height:30px}
.wave-bars span{width:5px;border-radius:999px;background:var(--brand-dark);animation:cajuiWave 1.05s ease-in-out infinite}
.wave-bars span:nth-child(2){animation-delay:.14s;background:var(--brand-primary)}
.wave-bars span:nth-child(3){animation-delay:.28s;background:var(--brand-dark)}
.wave-bars span:nth-child(4){animation-delay:.42s;background:var(--brand-primary)}
.wave-bars span:nth-child(5){animation-delay:.56s;background:var(--brand-accent)}
@keyframes cajuiWave{0%,100%{height:8px;opacity:.45}50%{height:30px;opacity:1}}
.upload-progress-track{width:min(360px,85%);height:6px;background:rgba(46,140,131,.18);border-radius:999px;overflow:hidden}
.upload-progress-bar{height:100%;width:38%;border-radius:999px;background:linear-gradient(90deg,var(--brand-dark),var(--brand-primary),var(--brand-accent));animation:cajuiSlide 1.35s ease-in-out infinite}
@keyframes cajuiSlide{0%{transform:translateX(-110%)}100%{transform:translateX(310%)}}
.ai-busy-overlay{position:fixed;inset:0;background:rgba(14,22,21,.46);backdrop-filter:blur(4px);display:flex;align-items:center;justify-content:center;z-index:110}
.ai-busy-card{background:#fff;border:1px solid var(--border);border-radius:18px;padding:24px 30px;max-width:420px;width:90%;text-align:center;box-shadow:0 18px 48px rgba(0,0,0,.28);display:flex;flex-direction:column;align-items:center;gap:12px}
body.dark-mode .ai-busy-card{background:var(--bg-card);color:var(--text-main)}

.eval-layout{display:grid;grid-template-columns:minmax(400px,1fr) minmax(520px,1.25fr);gap:24px;align-items:start}
@media(max-width:1120px){.eval-layout{grid-template-columns:1fr}}
.sticky-panel{position:sticky;top:76px;display:grid;gap:14px}
.audio-player-box{background:var(--sidebar-bg);color:#fff;padding:12px 14px;border-radius:12px;display:grid;gap:8px}
.audio-player-box audio{width:100%;height:34px}
.transcript-stream{background:#F8FAFA;border:1px solid var(--border);border-radius:12px;padding:12px;max-height:420px;overflow-y:auto;display:grid;gap:8px}
.bubble{padding:9px 12px;border-radius:12px;font-size:12.5px;max-width:92%}
.bubble-agent{background:#E3F5F2;border:1px solid #BFE5DF;justify-self:end}
.bubble-customer{background:#fff;border:1px solid #DCE5E3;justify-self:start}
.bubble-third{background:#EEF2FA;border:1px solid #C8D6F0;justify-self:start}
.bubble-system{background:#F7EFE6;border:1px dashed #D8BA9B;font-size:11.5px;color:#6E4B26;justify-self:stretch;max-width:100%}
.bubble small{display:block;font-size:10.5px;font-weight:700;color:var(--text-muted);margin-bottom:2px}
.bubble-edit-bar{display:flex;gap:5px;align-items:center;margin-top:6px;flex-wrap:wrap}
.alert-critical-banner{background:#FFF3F3;border:1.5px solid #E9A6A6;border-left:5px solid var(--danger);border-radius:12px;padding:12px 14px;margin-bottom:14px}
.draft-pill{font-size:11px;font-weight:700;color:var(--brand-dark);background:var(--brand-tint);padding:5px 11px;border-radius:999px}

.copilot-panel{border:1.5px solid #D5CCF8;background:#FAF9FF;border-radius:14px;padding:14px;display:flex;flex-direction:column;gap:10px}
.copilot-header{display:flex;align-items:center;justify-content:space-between;color:var(--ai-accent);font-weight:700;font-size:13px}
.copilot-thread{background:#fff;border:1px solid #E3DCF9;border-radius:12px;padding:10px 12px;min-height:110px;max-height:260px;overflow-y:auto;display:grid;gap:8px}
.cop-msg{padding:8px 11px;border-radius:10px;font-size:12px;line-height:1.45;white-space:pre-line}
.cop-msg.user{background:#EFEBFD;color:#2E2268;justify-self:end;max-width:88%;font-weight:600}
.cop-msg.assistant{background:#F7FAF9;border:1px solid #DCE5E3;color:var(--text-main);justify-self:start;max-width:96%}
.cop-msg small{display:block;font-size:10px;color:var(--ai-accent);margin-top:5px;border-top:1px dashed #E3DCF9;padding-top:4px}
.copilot-prompts{display:flex;flex-wrap:wrap;gap:6px}
.prompt-chip{background:#fff;border:1px solid #D5CCF8;color:var(--ai-accent);border-radius:999px;padding:4px 10px;font-size:11px;font-weight:600;cursor:pointer}
.prompt-chip:hover{background:var(--ai-accent);color:#fff}
.ai-toggle-pill{display:inline-flex;align-items:center;gap:7px;background:#FAF9FF;border:1.5px solid #D5CCF8;color:var(--ai-accent);padding:6px 12px;border-radius:999px;font-size:12px;font-weight:700;cursor:pointer}
.ai-toggle-pill input{width:15px;height:15px;accent-color:var(--ai-accent);cursor:pointer}

.score-summary{background:var(--sidebar-bg);color:#fff;border-radius:14px;padding:16px 20px;display:flex;align-items:center;justify-content:space-between;margin-bottom:14px}
.score-value{font-family:'Archivo Black',sans-serif;font-size:36px;color:var(--brand-primary)}
.score-summary.zeroed .score-value{color:#FF7D7D}
.section-card{border:1px solid var(--border);border-radius:14px;background:#fff;margin-bottom:14px;overflow:hidden}
.section-head{background:#F4F8F7;padding:11px 16px;font-size:12px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:var(--sidebar-bg);border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between}
.section-card.ncg .section-head{background:#FFF4F4;color:var(--danger);border-bottom-color:#F5CCCC}
.criterion-row{padding:14px 16px;border-bottom:1px solid #EDF2F1}
.criterion-row:last-child{border-bottom:0}
.criterion-top{display:flex;align-items:flex-start;justify-content:space-between;gap:12px;margin-bottom:10px}
.weight-badge{font-size:11px;font-weight:700;padding:2px 9px;border-radius:999px;background:#EDF4F3;color:var(--brand-dark);white-space:nowrap}
.weight-badge.critical{background:var(--danger-bg);color:var(--danger)}
.criterion-controls{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.option-group{display:flex;gap:6px;flex-wrap:wrap}
.choice-btn{padding:6px 12px;border-radius:8px;border:1.5px solid var(--border);background:#fff;font-size:12px;font-weight:600;color:var(--text-muted);cursor:pointer;transition:.12s}
.choice-btn:hover{border-color:var(--brand-dark)}
.choice-btn.is-ok{background:var(--success-bg);border-color:var(--success);color:var(--success)}
.choice-btn.is-partial{background:var(--warning-bg);border-color:var(--warning);color:var(--warning)}
.choice-btn.is-fail{background:var(--danger-bg);border-color:var(--danger);color:var(--danger)}
.choice-btn.is-na{background:#EDF1F1;border-color:#8FA2A0;color:var(--text-main)}
.criterion-note{margin-top:10px;padding-top:10px;border-top:1px dashed var(--border)}

.badge{display:inline-flex;align-items:center;gap:5px;font-size:11px;font-weight:700;padding:3px 10px;border-radius:999px;background:#E8F0EF;color:var(--sidebar-bg);white-space:nowrap}
.badge-success{background:var(--success-bg);color:var(--success)}
.badge-warning{background:var(--warning-bg);color:var(--warning)}
.badge-danger{background:var(--danger-bg);color:var(--danger)}
.badge-voice{background:var(--brand-tint);color:var(--brand-dark)}
.badge-chat{background:var(--brand-accent-tint);color:#865C30}
table{width:100%;border-collapse:collapse;font-size:12.5px}
th{text-align:left;padding:10px 12px;font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:.05em;color:var(--text-muted);border-bottom:2px solid var(--border);background:#F7FAF9}
td{padding:11px 12px;border-bottom:1px solid var(--border);vertical-align:middle}
tr:hover td{background:#FAFDFC}

.modal-overlay{position:fixed;inset:0;background:rgba(15,24,23,.58);display:flex;align-items:center;justify-content:center;padding:20px;z-index:80;overflow-y:auto}
.modal-dialog{background:#fff;border-radius:18px;max-width:1180px;width:100%;max-height:92vh;overflow-y:auto;padding:24px 26px;box-shadow:0 20px 60px rgba(0,0,0,.28)}
.otp-panel{background:#F3FBF9;border:2px solid var(--brand-dark);border-radius:14px;padding:18px;margin-top:16px}
.otp-code-display{display:inline-block;background:var(--sidebar-bg);color:var(--brand-primary);font-family:'Archivo Black',sans-serif;font-size:20px;letter-spacing:3px;padding:6px 16px;border-radius:10px;margin:6px 0}
.kpi-strip{background:#F7FAF9;border:1px solid var(--border);border-radius:12px;padding:12px 14px;margin-bottom:14px}
.kpi-strip-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:8px}
.kpi-pill{background:#fff;border:1px solid var(--border);border-radius:9px;padding:8px 10px}
.kpi-pill small{display:block;font-size:10px;text-transform:uppercase;letter-spacing:.04em;color:var(--text-muted);font-weight:700}
.kpi-pill b{font-size:14px;color:var(--sidebar-bg)}
.kpi-pill.ok{border-left:3px solid var(--success)}
.kpi-pill.warn{border-left:3px solid var(--warning)}
.kpi-pill.bad{border-left:3px solid var(--danger)}
.confidential-bar{background:#FFF5F5;border:1.5px solid #E5A5A5;border-radius:12px;padding:10px 14px;margin-bottom:14px;display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
.speed-bar{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-top:8px}
.speed-btn{padding:3px 9px;border-radius:7px;border:1px solid rgba(255,255,255,.22);background:rgba(255,255,255,.08);color:#fff;font-size:11px;font-weight:700;cursor:pointer}
.speed-btn.active{background:var(--brand-primary);color:#122422;border-color:var(--brand-primary)}
.listen-gate{font-size:11px;font-weight:700;padding:3px 9px;border-radius:999px;background:rgba(255,193,7,.18);color:#FFE28A}
.listen-gate.done{background:rgba(79,179,169,.26);color:#A8F0E8}
.item-code-pill{display:inline-block;background:#E8F2F0;color:var(--brand-dark);font-family:'Archivo Black',sans-serif;font-size:11px;padding:2px 7px;border-radius:6px;margin-right:7px;letter-spacing:.02em}
.section-card.ncg .item-code-pill{background:#FDECEC;color:var(--danger)}
.ts-link{cursor:pointer;text-decoration:underline dotted;color:var(--brand-dark);font-weight:700}
.bubble.is-playing{outline:2px solid var(--brand-primary);box-shadow:0 0 0 4px rgba(79,179,169,.18)}
.type-badge{display:inline-flex;align-items:center;gap:4px;font-size:10.5px;font-weight:700;padding:2px 8px;border-radius:6px;background:#F0F4F3;color:var(--sidebar-bg);border:1px solid var(--border)}
.util-group{display:inline-flex;align-items:center;gap:5px;background:#F4F8F7;border:1px solid var(--border);border-radius:10px;padding:3px 6px}
.util-btn{border:0;background:transparent;color:var(--sidebar-bg);padding:4px 7px;border-radius:7px;font-size:11.5px;font-weight:700;cursor:pointer;display:inline-flex;align-items:center;gap:4px}
.util-btn:hover{background:#E2EEEC}
.util-select{border:0;background:transparent;color:var(--sidebar-bg);font-size:11.5px;font-weight:700;cursor:pointer;padding:3px 4px;outline:none}
.shift-warn{margin-top:5px;font-size:11px;font-weight:600;color:#9A6500;background:#FFF7E0;border:1px solid #F0D27A;border-radius:8px;padding:5px 8px}
.evo-chart{display:flex;align-items:flex-end;gap:8px;height:150px;padding:12px 6px 4px;overflow-x:auto}
.evo-col{flex:1;min-width:34px;display:flex;flex-direction:column;align-items:center;gap:4px}
.evo-bar{width:100%;max-width:34px;border-radius:6px 6px 2px 2px;transition:.2s}
.evo-col small{font-size:10px;color:var(--text-muted);white-space:nowrap}
.evo-col b{font-size:11px;color:var(--sidebar-bg)}
body.dark-mode{background:#0E1615;--surface-bg:#0E1615;--bg:#111B1A;--bg-app:#0E1615;--card-bg:#162221;--bg-card:#162221;--bg-card-soft:#1B2A29;--border:#2A3D3B;--text-main:#E9F2F1;--text-muted:#9BB2AF;--brand-tint:#1C3532;--brand-accent-tint:#2D261D;--success-bg:#142E24;--warning-bg:#332813;--danger-bg:#361919;--ai-bg:#211C35}
body.dark-mode .sub-header,body.dark-mode .filter-bar,body.dark-mode .card,body.dark-mode .stat-card,body.dark-mode .modal-dialog,body.dark-mode .section-card,body.dark-mode .step-item,body.dark-mode .switch-card{background:var(--bg-card);color:var(--text-main);border-color:var(--border)}
body.dark-mode .pie-legend-val,body.dark-mode .stat-card b{color:var(--text-main)}
body.dark-mode .pareto-bar-track,body.dark-mode .progress-bar-bg{background:#233533}
body.dark-mode .field input,body.dark-mode .field select,body.dark-mode .field textarea,body.dark-mode .dropzone,body.dark-mode .kpi-pill,body.dark-mode .kpi-strip,body.dark-mode .choice-btn,body.dark-mode .transcript-stream{background:#111B1A;color:var(--text-main);border-color:var(--border)}
body.dark-mode .bubble-customer{background:#1D2C2B;color:var(--text-main);border-color:var(--border)}
body.dark-mode .bubble-agent{background:#173431;color:#E7FAF7;border-color:#2A5C56}
body.dark-mode .bubble-system{background:#282117;color:#F0D6B2;border-color:#4B3E2B}
body.dark-mode .section-head,body.dark-mode th{background:#1B2B2A;color:var(--text-main)}
body.dark-mode tr:hover td{background:#1A2928}
body.dark-mode .util-group{background:#1B2A29;border-color:var(--border)}
body.dark-mode .util-btn,body.dark-mode .util-select,body.dark-mode h1,body.dark-mode h2,body.dark-mode h3,body.dark-mode .kpi-pill b,body.dark-mode .evo-col b,body.dark-mode .type-badge{color:var(--text-main)}
body.dark-mode .type-badge{background:#1E2E2D}
body.dark-mode .btn-ghost,body.dark-mode .btn-secondary{background:#1B2A29;color:var(--text-main);border-color:var(--border)}
@media(max-width:980px){.kpi-strip-grid{grid-template-columns:repeat(2,1fr)}}
.toast{position:fixed;bottom:22px;right:22px;background:var(--sidebar-bg);color:#fff;border-left:4px solid var(--brand-primary);padding:12px 18px;border-radius:12px;font-size:13px;font-weight:600;box-shadow:0 10px 28px rgba(0,0,0,.24);z-index:120;display:none}

@media print{
  body{background:#fff}
  .site-navbar,.top-hover-sensor,.sub-header,.modal-overlay{display:none!important}
  #printContainer{display:block!important}
}
.bi-subtabs{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-bottom:14px;background:var(--card-bg);padding:8px 10px;border-radius:14px;border:1px solid var(--border);box-shadow:var(--shadow)}
.bi-subtab-btn{border:1px solid transparent;background:transparent;color:var(--text-muted);padding:8px 13px;border-radius:10px;font-size:12.5px;font-weight:700;cursor:pointer;display:inline-flex;align-items:center;gap:6px;transition:.15s}
.bi-subtab-btn:hover{background:var(--surface-bg);color:var(--text-main)}
.bi-subtab-btn.active{background:linear-gradient(135deg,#133532 0%,#235751 100%);color:#fff;box-shadow:0 3px 10px rgba(19,53,50,.22)}
.bi-subtab-btn.active-green{background:linear-gradient(135deg,#125C3E 0%,#1B8755 100%);color:#fff;box-shadow:0 3px 10px rgba(27,135,85,.25)}
.bi-sticky-filters{position:sticky;top:62px;z-index:25;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:6px;padding:8px 12px;margin-bottom:12px;border-radius:12px;background:rgba(19,35,34,.94);backdrop-filter:blur(12px);color:#fff;border:1px solid rgba(79,179,169,.4);box-shadow:0 6px 20px rgba(0,0,0,.18)}
.bi-updating-pill{position:fixed;bottom:22px;left:22px;z-index:115;background:#132322;color:#8CEBE0;border:1px solid rgba(79,179,169,.45);padding:8px 14px;border-radius:999px;font-size:12px;font-weight:700;box-shadow:0 8px 24px rgba(0,0,0,.25);display:none}
.cx-strip-bar{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin:2px 0 10px}
.cx-strip-title{font-size:12.5px;font-weight:800;color:#113933;letter-spacing:-.01em}
.cx-strip-hint{font-size:11.5px;color:#64748B}
.cx-strip-toggle{display:inline-flex;background:#FFFFFF;border:1px solid #DCE5E3;padding:3px;border-radius:10px;gap:3px}
.cx-strip-toggle button{border:0;background:transparent;color:#526764;font-family:inherit;font-size:11.5px;font-weight:700;padding:5px 11px;border-radius:7px;cursor:pointer;transition:.14s}
.cx-strip-toggle button:hover{color:#113933;background:#F0F9F7}
.cx-strip-toggle button.active{background:#113933;color:#FFFFFF}
.kpi-mom-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-bottom:16px}
.kpi-mom-card{background:#FFFFFF;border:1px solid #DCE5E3;border-top:3px solid #15803D;border-radius:14px;padding:15px 16px 12px;cursor:pointer;transition:.16s;display:flex;flex-direction:column;gap:8px;box-shadow:0 2px 10px rgba(17,57,51,.04)}
.kpi-mom-card.is-alert{border-top-color:#C2412D}
.kpi-mom-card:hover{transform:translateY(-2px);border-color:#1F7A6E;box-shadow:0 8px 22px rgba(17,57,51,.09)}
.kpi-mom-card.active{border-color:#113933;box-shadow:0 0 0 2px rgba(17,57,51,.18);background:#F2FAF8}
.kpi-mom-top{display:flex;justify-content:space-between;align-items:center;gap:8px}
.kpi-mom-label{font-size:11px;font-weight:800;color:#475569;text-transform:uppercase;letter-spacing:.05em}
.kpi-mom-mid{display:flex;align-items:baseline;justify-content:space-between;gap:8px}
.kpi-mom-val{font-size:27px;font-weight:800;letter-spacing:-.025em;line-height:1.05}
.kpi-mom-meta{font-size:11px;color:#64748B;font-weight:600;white-space:nowrap}
.kpi-mom-foot{display:flex;justify-content:space-between;align-items:center;gap:8px;padding-top:8px;border-top:1px solid #EEF3F2;font-size:11px}
.kpi-mom-act{color:#64748B;font-weight:600}
.kpi-mom-card.active .kpi-mom-act{color:#113933;font-weight:700}
.kpi-mom-link{border:0;background:transparent;color:#1F7A6E;font-family:inherit;font-size:11px;font-weight:700;cursor:pointer;padding:2px 4px;border-radius:6px}
.kpi-mom-link:hover{background:#E6F4F1;color:#113933}
@media(max-width:1100px){.kpi-mom-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:680px){.kpi-mom-grid{grid-template-columns:1fr}}
.bi-inline-filters{display:flex;gap:8px;flex-wrap:wrap;align-items:center;padding:8px 11px;border-radius:11px;background:var(--surface-bg);border:1px solid var(--border);margin-bottom:12px;font-size:12px}
.bi-inline-filters select{padding:5px 9px;border-radius:8px;border:1px solid var(--border);background:var(--card-bg);color:var(--text-main);font-size:12px;font-weight:600;max-width:210px}
.bi-inline-filters label{font-size:11px;font-weight:700;color:var(--text-muted);text-transform:uppercase;letter-spacing:.04em}
.bi-legend-bar{display:flex;gap:12px;flex-wrap:wrap;align-items:center;font-size:11.5px;color:var(--text-muted);padding:7px 10px;border-radius:9px;background:var(--surface-bg);border:1px solid var(--border);margin-top:8px}
.bi-legend-item{display:inline-flex;align-items:center;gap:5px;font-weight:600}
.bi-legend-dot{width:10px;height:10px;border-radius:50%;display:inline-block;flex-shrink:0}
.quad-box.clickable{cursor:pointer;border:2px solid transparent;transition:.15s}
.quad-box.clickable:hover{transform:translateY(-2px);box-shadow:0 4px 12px rgba(0,0,0,.09)}
.quad-box.clickable.active-quad{border-color:#132322;box-shadow:0 4px 14px rgba(0,0,0,.15)}
.bi-green-card{background:linear-gradient(145deg,#EAF9F1 0%,#F4FBF8 55%,#E3F6EC 100%);border:2px solid #2A9D68;border-radius:16px;padding:18px 20px;box-shadow:0 8px 26px rgba(27,135,85,.12);margin-bottom:16px}
.bi-green-header{display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:12px;padding-bottom:14px;border-bottom:1.5px solid rgba(27,135,85,.22);margin-bottom:14px}
.bi-audience-pills{display:flex;gap:6px;flex-wrap:wrap;margin-bottom:14px}
.bi-aud-btn{border:1.5px solid rgba(27,135,85,.35);background:#fff;color:#145A3A;padding:7px 13px;border-radius:10px;font-size:12px;font-weight:700;cursor:pointer;transition:.15s}
.bi-aud-btn.active{background:#1B8755;color:#fff;border-color:#1B8755;box-shadow:0 3px 10px rgba(27,135,85,.28)}
.sim-box{background:linear-gradient(135deg,#F3F9F8 0%,#EEF6FD 100%);border:1.5px solid rgba(46,140,131,.35);border-radius:14px;padding:15px}
.pie-legend-val{white-space:nowrap;flex-shrink:0}
body.dark-mode .bi-subtabs,body.dark-mode .kpi-mom-card,body.dark-mode .cx-strip-toggle{background:var(--bg-card);border-color:var(--border)}
body.dark-mode .cx-strip-title{color:#A7E6D8}
body.dark-mode .kpi-mom-foot{border-top-color:#233B37}
body.dark-mode .bi-inline-filters,body.dark-mode .bi-legend-bar{background:#13201F;border-color:var(--border)}
body.dark-mode .bi-inline-filters select{background:#1B2A29;color:var(--text-main)}
body.dark-mode .bi-green-card{background:linear-gradient(145deg,#112A20 0%,#152C24 100%);border-color:#2A9D68}
body.dark-mode .bi-green-card [style*="background:#fff"],body.dark-mode .bi-green-card [style*="background: #fff"]{background:#162422!important;color:var(--text-main)!important}
body.dark-mode .bi-green-card [style*="color:#0E3D28"],body.dark-mode .bi-green-card [style*="color:#113933"],body.dark-mode .bi-green-card [style*="color:#145A3A"]{color:#9CF0C4!important}
body.dark-mode .bi-green-card [style*="color:#235C42"]{color:#B6DFCA!important}
body.dark-mode .bi-green-card [style*="background:#EAF9F1"]{background:#143025!important;border-color:#256B4E!important}
body.dark-mode .bi-green-card [style*="background:#FFF6F6"]{background:#301A1A!important;border-color:#6B2A2A!important}
body.dark-mode .bi-green-card [style*="background:#F4F8F7"]{background:#142120!important}
.card table{width:100%;border-collapse:collapse}
.card th,.card td{vertical-align:middle}
@media(max-width:960px){.bi-green-card .grid-2,.card .grid-2{grid-template-columns:1fr!important}}
body.dark-mode .bi-aud-btn{background:#182D26;color:#9CF0C4}
body.dark-mode .bi-aud-btn.active{background:#1B8755;color:#fff}
body.dark-mode .sim-box{background:#142525;border-color:#2B5B56}
/* V13.2 Executive Consulting Design System (White Canvas · Verde Cajuí · Responsive) */
.bi-takeaway-banner{background:#F0F9F7;color:#0F2421;border-radius:12px;padding:12px 16px;margin-bottom:12px;border:1px solid #BFE3DA;border-left:4px solid #1F7A6E}
.bi-takeaway-banner small{display:block;font-size:10px;font-weight:700;letter-spacing:.07em;text-transform:uppercase;color:#1F7A6E;margin-bottom:3px}
.bi-takeaway-banner p{font-size:13px;line-height:1.48;margin:0;color:#0F2421;font-weight:500}
.bi-sc-layout{display:grid;grid-template-columns:300px 1fr;gap:14px;align-items:start}
.bi-sc-list{display:flex;flex-direction:column;gap:7px;max-height:540px;overflow-y:auto;padding-right:4px}
.bi-sc-item{cursor:pointer;padding:10px 12px;border-radius:11px;border:1px solid var(--border);background:var(--surface-bg);transition:.15s;display:flex;flex-direction:column;gap:4px}
.bi-sc-item:hover{border-color:#1F7A6E;background:var(--card-bg)}
.bi-sc-item.active{border-color:#113933;background:#F0F9F7;box-shadow:0 4px 12px rgba(17,57,51,.08)}
.bi-sc-dossier{border:1px solid var(--border);border-radius:14px;padding:16px 18px;background:var(--card-bg)}
.bi-hyp-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:10px;margin-top:12px}
.bi-hyp-card{border:1px solid var(--border);border-left:4px solid #1F7A6E;border-radius:12px;padding:12px 13px;background:var(--surface-bg);font-size:12px;display:flex;flex-direction:column;gap:6px}
.bi-hyp-card.st-valid{border-left-color:#15803D}
.bi-hyp-card.st-partial{border-left-color:#D97706}
.bi-hyp-card.st-discarded{border-left-color:#94A3B8;opacity:.82}
.bi-hyp-card.excluded{opacity:.48;border-style:dashed}

/* Sleek Icon-Only AI Trigger */
.cx-ai-icon-btn{display:inline-flex!important;align-items:center;justify-content:center;width:32px;height:32px;padding:0!important;border-radius:50%!important;background:rgba(255,255,255,.14)!important;border:1px solid rgba(140,235,224,.45)!important;color:#9CF0C4!important;cursor:pointer;transition:.16s}
.cx-ai-icon-btn:hover{background:#1F7A6E!important;color:#FFFFFF!important;transform:translateY(-1px)}
.cx-ai-icon-btn.dark{background:#F0F9F7!important;border:1px solid #BFE3DA!important;color:#113933!important;width:36px;height:36px}
.cx-ai-icon-btn.dark:hover{background:#113933!important;color:#FFFFFF!important}
.cx-btn-icon-soft{display:inline-flex;align-items:center;justify-content:center;width:34px;height:34px;border-radius:9px;border:1px solid #DCE5E3;background:#FFFFFF;color:#113933;cursor:pointer;flex-shrink:0;transition:.15s}
.cx-btn-icon-soft:hover{background:#113933;color:#FFFFFF;border-color:#113933}
.cx-ai-fab{position:fixed;right:24px;bottom:24px;z-index:950;width:46px;height:46px;border-radius:50%;border:1px solid rgba(255,255,255,.28);background:linear-gradient(135deg,#113933 0%,#1F7A6E 100%);color:#FFFFFF;display:inline-flex;align-items:center;justify-content:center;cursor:pointer;box-shadow:0 10px 24px rgba(17,57,51,.32);transition:.18s}
.cx-ai-fab:hover{transform:translateY(-2px) scale(1.05);box-shadow:0 14px 30px rgba(17,57,51,.42)}

/* Executive White-Canvas Shell */
.cx-exec-shell{background:#F5F7F6;border:1px solid #E2E8F0;border-radius:18px;padding:24px 26px;color:#0F2421;box-shadow:0 4px 20px rgba(15,36,33,.04)}
.cx-exec-header{display:flex;justify-content:space-between;align-items:flex-start;gap:16px;flex-wrap:wrap;margin-bottom:16px}
.cx-exec-header h2{font-size:24px;font-weight:800;letter-spacing:-.02em;color:#113933;margin:0;line-height:1.2}
.cx-exec-header p{font-size:13px;color:#526764;margin:4px 0 0}
.cx-title-accent{color:#C2412D;font-weight:800}
.cx-toolbar{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.cx-tool-btn{display:inline-flex;align-items:center;gap:6px;padding:8px 13px;border-radius:9px;border:1px solid #CBD5E1;background:#FFFFFF;color:#113933;font-family:inherit;font-size:12px;font-weight:700;cursor:pointer;transition:.15s}
.cx-tool-btn:hover{border-color:#113933;background:#F8FAFC}
.cx-tool-btn.primary{background:#113933;color:#FFFFFF;border-color:#113933}
.cx-tool-btn.primary:hover{background:#1F7A6E;border-color:#1F7A6E}

/* Audience Bar */
.cx-aud-bar{display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:14px}
.cx-aud-pills{display:inline-flex;gap:4px;background:#FFFFFF;border:1px solid #DCE5E3;padding:4px;border-radius:11px;flex-wrap:wrap}
.cx-aud-btn{border:0;background:transparent;color:#475569;font-family:inherit;font-size:12px;font-weight:600;padding:7px 12px;border-radius:8px;cursor:pointer;transition:.14s}
.cx-aud-btn:hover{color:#113933;background:#F0F9F7}
.cx-aud-btn.active{background:#113933;color:#FFFFFF;font-weight:700}
.cx-aud-filters{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.cx-aud-filters select{padding:7px 11px;border-radius:9px;border:1px solid #CBD5E1;background:#FFFFFF;font-size:12px;font-weight:600;color:#113933}
.cx-view-toggle{border:1px solid #1F7A6E;background:#FFFFFF;color:#1F7A6E;font-family:inherit;font-size:12px;font-weight:700;padding:7px 12px;border-radius:9px;cursor:pointer}
.cx-view-toggle.active{background:#1F7A6E;color:#FFFFFF}

/* Callouts & Circular Icons */
.cx-circle-ic{display:inline-flex;align-items:center;justify-content:center;border-radius:50%;flex-shrink:0}
.cx-circle-ic.tone-brand{background:#E6F4F1;color:#113933}
.cx-circle-ic.tone-teal{background:#E6F4F1;color:#1F7A6E}
.cx-circle-ic.tone-green{background:#E9F7EF;color:#15803D}
.cx-circle-ic.tone-rose{background:#C2412D;color:#FFFFFF}
.cx-circle-ic.tone-amber{background:#FEF6E7;color:#D97706}
.cx-circle-ic.tone-slate{background:#EDF1F7;color:#334155}
.cx-circle-ic.tone-white{background:#FFFFFF;color:#C2412D}
.cx-circle-ic.tone-solid-rose{background:#C2412D;color:#FFFFFF}
.cx-circle-ic.tone-solid-brand{background:#113933;color:#FFFFFF}
.cx-circle-ic.tone-solid-teal{background:#1F7A6E;color:#FFFFFF}
.cx-circle-ic.tone-solid-amber{background:#D97706;color:#FFFFFF}
.cx-circle-ic.tone-solid-slate{background:#475569;color:#FFFFFF}

.cx-callout{display:flex;align-items:center;gap:14px;background:#FDF6F3;border:1px solid #EBC0B1;border-radius:14px;padding:12px 16px;margin-bottom:18px}
.cx-callout-body{flex:1;min-width:0}
.cx-callout-body p{margin:0;font-size:13.5px;line-height:1.5;color:#1E293B;font-weight:500}
.cx-callout-input{width:100%;border:1px solid #1F7A6E;border-radius:8px;padding:8px 10px;font-family:inherit;font-size:13px;background:#FFFFFF;color:#0F2421}
.cx-callout-dark{display:flex;align-items:center;gap:14px;background:#113933;color:#FFFFFF;border-radius:14px;padding:14px 18px;margin-bottom:14px;flex-wrap:wrap}
.cx-callout-dark p{margin:0;flex:1;min-width:220px;font-size:13.5px;line-height:1.5;color:#F0F9F7}
.cx-callout-dark p b{color:#F0C9BC}
.cx-seg-toggle{display:inline-flex;background:rgba(255,255,255,.12);padding:3px;border-radius:9px;gap:3px}
.cx-seg-toggle button{border:0;background:transparent;color:#CBD5E1;font-family:inherit;font-size:11.5px;font-weight:700;padding:5px 11px;border-radius:7px;cursor:pointer}
.cx-seg-toggle button.active{background:#FFFFFF;color:#113933}

/* Sections, Cards & Grids */
.cx-section{margin-bottom:22px}
.cx-sec-label{font-size:14px;font-weight:800;color:#113933;margin-bottom:12px;display:flex;align-items:center;gap:9px;letter-spacing:-.01em}
.cx-sec-label span:first-child{display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;background:#113933;color:#FFFFFF;font-size:11px;font-weight:800}
.cx-grid-2{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-bottom:14px}
.cx-card{background:#FFFFFF;border:1px solid #E2E8F0;border-radius:14px;padding:16px 18px;box-shadow:0 2px 10px rgba(15,36,33,.035);margin-bottom:14px}
.cx-grid-2>.cx-card{margin-bottom:0}
.cx-card-head{display:flex;justify-content:space-between;align-items:flex-start;gap:10px;margin-bottom:12px;flex-wrap:wrap}
.cx-card-head h3{font-size:15px;font-weight:800;color:#113933;margin:0;letter-spacing:-.01em}
.cx-sub-note{font-size:11.5px;color:#64748B;font-weight:500}
.cx-muted{font-size:12px;color:#64748B;margin:0}

/* KPI Grid + SCR + COPC */
.cx-kpi-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-bottom:16px}
.cx-kpi-card{background:#FFFFFF;border:1px solid #DCE5E3;border-top:3px solid #15803D;border-radius:12px;padding:15px 16px;box-shadow:0 2px 10px rgba(17,57,51,.04);display:flex;flex-direction:column;gap:10px}
.cx-kpi-card.is-alert{border-top-color:#C2412D}
.cx-kpi-head-row{display:flex;justify-content:space-between;align-items:center;gap:8px}
.cx-kpi-label{font-size:11px;font-weight:800;color:#475569;text-transform:uppercase;letter-spacing:.05em}
.cx-kpi-status{font-size:10px;font-weight:700;padding:2px 8px;border-radius:99px}
.cx-kpi-status.ok{background:#E9F7EF;color:#14532D}
.cx-kpi-status.bad{background:#FDF2EE;color:#9A301F}
.cx-kpi-value{font-size:28px;font-weight:800;letter-spacing:-.025em;line-height:1.05;color:#113933}
.cx-kpi-value.bad{color:#9A301F}
.cx-kpi-foot{display:flex;justify-content:space-between;align-items:center;gap:8px;padding-top:9px;border-top:1px solid #EEF3F2;flex-wrap:wrap;font-size:11px}
.cx-kpi-meta-txt{color:#64748B;font-weight:600}
.cx-kpi-inline-deltas{display:inline-flex;align-items:center;gap:4px}
.cx-kpi-inline-deltas b.pos{color:#15803D;font-weight:700}
.cx-kpi-inline-deltas b.neg{color:#C2412D;font-weight:700}
.cx-sep{color:#CBD5E1}
.cx-story-card{background:#FFFFFF;border:1px solid #DCE5E3;border-left:4px solid #113933;border-radius:11px;padding:12px 16px;margin-bottom:14px;box-shadow:0 1px 6px rgba(17,57,51,.03)}
.cx-story-card.is-mid{border-left-color:#C2412D}
.cx-story-card.is-end{border-left-color:#15803D}
.cx-story-tag{display:inline-block;font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.07em;color:#1F7A6E;margin-bottom:4px}
.cx-story-card.is-mid .cx-story-tag{color:#9A301F}
.cx-story-card.is-end .cx-story-tag{color:#14532D}
.cx-story-card p{margin:0;font-size:13px;line-height:1.52;color:#1E293B}
.cx-fo-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:11px;margin-bottom:14px}
.cx-fo-box{background:#FFFFFF;border:1px solid #DCE5E3;border-radius:12px;padding:12px 14px;display:flex;flex-direction:column;gap:3px}
.cx-fo-box.is-fo{background:#FDF6F3;border-color:#EBC0B1;border-left:4px solid #C2412D}
.cx-fo-box.is-ext{background:#F2FAF5;border-color:#B8E6CA;border-left:4px solid #1F7A6E}
.cx-fo-box small{font-size:10px;font-weight:800;text-transform:uppercase;letter-spacing:.04em;color:#526764}
.cx-fo-box b{font-size:22px;font-weight:800;color:#113933}
.cx-fo-box.is-fo b{color:#9A301F}
.cx-fo-box span{font-size:11px;color:#64748B}
.cx-area-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:11px}
.cx-area-card{background:#F5F7F6;border:1px solid #DCE5E3;border-top:3px solid #1F7A6E;border-radius:11px;padding:12px 13px;display:flex;flex-direction:column;gap:6px}
.cx-area-top{display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap}
.cx-area-top b{font-size:12.5px;color:#113933}
.cx-area-focus{font-size:11px;font-weight:700;color:#C2412D}
.cx-area-card p{margin:0;font-size:11.8px;line-height:1.42;color:#334155}
.cx-mini-title{font-size:12px;font-weight:800;color:#113933;margin-bottom:8px;text-transform:uppercase;letter-spacing:.04em}
.cx-delta-pill{display:inline-flex;align-items:center;gap:3px;font-size:10.5px;font-weight:700;padding:2px 7px;border-radius:99px;white-space:nowrap}
.cx-delta-pill.good{background:#E9F7EF;color:#14532D}
.cx-delta-pill.bad{background:#FDF2EE;color:#9A301F}
.cx-evo-pill{display:inline-block;padding:5px 14px;border-radius:8px;font-size:11.5px;font-weight:700}
.cx-evo-pill.good{background:#E9F7EF;color:#14532D;border:1px solid #BBF7D0}
.cx-evo-pill.bad{background:#FDF2EE;color:#9A301F;border:1px solid #F0C9BC}

.cx-scr-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-bottom:12px}
.cx-scr-card{background:#FFFFFF;border:1px solid #E2E8F0;border-top:3px solid #113933;border-radius:12px;padding:12px 14px}
.cx-scr-card.is-alert{border-top-color:#C2412D}
.cx-scr-card.is-ok{border-top-color:#15803D}
.cx-scr-card small{font-size:10.5px;font-weight:800;text-transform:uppercase;letter-spacing:.06em;color:#64748B;display:block;margin-bottom:4px}
.cx-scr-card p{margin:0;font-size:12.5px;line-height:1.45;color:#1E293B}
.cx-copc-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin-bottom:14px}
.cx-copc-card{background:#FFFFFF;border:1px solid #E2E8F0;border-radius:12px;padding:13px 14px;display:flex;flex-direction:column;gap:4px}
.cx-copc-card.ok{border-left:4px solid #15803D}.cx-copc-card.bad{border-left:4px solid #C2412D}
.cx-copc-card small{font-size:10.5px;font-weight:800;text-transform:uppercase;color:#113933}
.cx-copc-card strong{font-size:19px;font-weight:800;color:#0F2421}
.cx-copc-kpi{font-size:11px;color:#64748B}
.cx-copc-card p{margin:4px 0 0;font-size:11px;color:#475569;line-height:1.35}

/* Tables & Heatmaps */
.cx-table{width:100%;border-collapse:collapse;font-size:12px}
.cx-table thead th{background:#113933;color:#FFFFFF;font-size:11px;font-weight:700;padding:9px 10px;text-align:left;white-space:nowrap}
.cx-table tbody td{padding:8px 10px;border-bottom:1px solid #EDF2F7;vertical-align:top;color:#1E293B;line-height:1.4}
.cx-table tbody tr.is-click{cursor:pointer}
.cx-table tbody tr.is-click:hover td{background:#F0F9F7}
.cx-table tbody tr.is-selected td{background:#E9F7EF}
.cx-cell-missed{background:#FDF6F3!important;color:#6E1F13}
.cx-cell-expected{background:#F2FAF5!important;color:#0E4D2C}

.cx-hm-table{width:100%;border-collapse:separate;border-spacing:3px;font-size:12px}
.cx-hm-table th{background:#113933;color:#FFFFFF;padding:8px 10px;border-radius:6px;font-size:11px;font-weight:700;text-align:center}
.cx-hm-table td{padding:9px 10px;border-radius:6px;text-align:center}
.cx-hm-table.compact td{padding:7px 8px}
.cx-hm-total,.cx-hm-foot td{background:#EDF1F7;color:#113933;font-weight:800}
.cx-hm-grand{background:#113933!important;color:#FFFFFF!important}

/* Movement Macro + Stacked Bars */
.cx-move-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:10px}
.cx-move-card{border-radius:12px;padding:12px 10px;text-align:center;border:1px solid #E2E8F0;background:#FFFFFF;display:flex;flex-direction:column;gap:2px}
.cx-move-card small{font-size:10.5px;font-weight:700;color:#334155}
.cx-move-card b{font-size:28px;font-weight:800;line-height:1.1;margin:4px 0}
.cx-move-card span{font-size:11px;color:#64748B;font-weight:600}
.cx-move-card em{font-style:normal;font-size:10.5px;color:#475569;margin-top:2px}
.cx-move-card.tone-slate{background:#F8FAFC;border-color:#CBD5E1}.cx-move-card.tone-slate b{color:#113933}
.cx-move-card.tone-green{background:#F2FAF5;border-color:#A7DFC0}.cx-move-card.tone-green b{color:#15803D}
.cx-move-card.tone-rose{background:#FDF6F3;border-color:#EBC0B1}.cx-move-card.tone-rose b{color:#C2412D}
.cx-move-card.tone-amber{background:#FEF9EF;border-color:#F4D59E}.cx-move-card.tone-amber b{color:#D97706}

.cx-stack-row{display:grid;grid-template-columns:135px 1fr 78px;align-items:center;gap:10px;margin-bottom:8px}
.cx-stack-lbl{font-size:11.5px;font-weight:700;color:#113933;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cx-stack-lbl span{color:#64748B;font-weight:500}
.cx-stack-track{display:flex;height:24px;border-radius:6px;overflow:hidden;background:#EDF1F7}
.cx-stack-track>div{display:flex;align-items:center;justify-content:center;color:#FFFFFF;font-size:10.5px;font-weight:700;min-width:16px}
.cx-saldo-pill{text-align:center;font-size:10.5px;font-weight:800;padding:4px 8px;border-radius:8px;white-space:nowrap}
.cx-saldo-pill.good{background:#E9F7EF;color:#14532D;border:1px solid #BBF7D0}
.cx-saldo-pill.bad{background:#FDF2EE;color:#9A301F;border:1px solid #F0C9BC}

/* 5 Pillar Cards + Coverage + Projection + Decisions */
.cx-pillar-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(205px,1fr));gap:12px}
.cx-pillar-card{background:#FFFFFF;border:1px solid #E2E8F0;border-radius:14px;padding:14px;box-shadow:0 2px 8px rgba(15,36,33,.03)}
.cx-pillar-head{display:flex;align-items:center;gap:10px;padding-bottom:10px;margin-bottom:10px;border-bottom:1px solid #F0C9BC}
.cx-pillar-head b{display:block;font-size:12.5px;color:#113933;line-height:1.25}
.cx-pillar-head span{font-size:11px;font-weight:700;color:#C2412D}
.cx-pillar-card ul{margin:0;padding-left:15px;font-size:11.5px;line-height:1.45;color:#334155}
.cx-pillar-card li{margin-bottom:4px}
.cx-pillar-card li::marker{color:#C2412D}

.cx-info-bar{display:flex;align-items:center;gap:8px;background:#EDF4F3;border-radius:9px;padding:9px 12px;font-size:12px;color:#113933;margin-top:10px}
.cx-cov-bar{display:flex;height:12px;border-radius:99px;overflow:hidden;background:#EDF1F7;margin-bottom:12px}
.cx-proj-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px}
.cx-proj-box{border:1px solid #E2E8F0;border-radius:12px;padding:12px;background:#F8FAFC}
.cx-proj-box small{font-size:10.5px;font-weight:700;color:#64748B;text-transform:uppercase;display:block}
.cx-proj-box b{font-size:26px;font-weight:800;color:#113933;display:block;margin:3px 0}
.cx-proj-box span{font-size:11px;color:#475569}
.cx-proj-box.is-base{background:#F2FAF5;border-color:#A7DFC0}.cx-proj-box.is-base b{color:#15803D}
.cx-proj-box.is-evit{background:#E9F7EF;border-color:#15803D}.cx-proj-box.is-evit b{color:#0E4D2C}
.cx-dec-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px}
.cx-dec-card{border:1px solid #E2E8F0;border-radius:12px;padding:13px 14px;background:#F8FAFC;display:flex;flex-direction:column;gap:8px}
.cx-dec-num{display:inline-flex;align-items:center;justify-content:center;width:24px;height:24px;border-radius:50%;background:#113933;color:#FFFFFF;font-size:11.5px;font-weight:800}
.cx-dec-card p{margin:0;font-size:12.5px;color:#0F2421;line-height:1.45;font-weight:600}
.cx-dec-meta{display:flex;flex-direction:column;gap:4px;font-size:11px;color:#475569;margin-top:auto}

/* Pills & Badges */
.cx-pill-green,.cx-pill-rose,.cx-pill-slate,.cx-role-pill,.cx-tier-pill,.cx-q-badge{display:inline-block;padding:3px 8px;border-radius:99px;font-size:10.5px;font-weight:700;white-space:nowrap}
.cx-pill-green{background:#E9F7EF;color:#14532D}
.cx-pill-rose{background:#FDF2EE;color:#9A301F}
.cx-pill-slate{background:#EDF1F7;color:#334155}
.cx-role-pill{background:#F0F9F7;color:#113933;border:1px solid #BFE3DA}
.cx-tier-pill.max{background:#C2412D;color:#FFFFFF}
.cx-tier-pill.high{background:#FEF6E7;color:#C2410C}
.cx-tier-pill.mon{background:#EDF1F7;color:#334155}
.cx-q-badge.q1{background:#E9F7EF;color:#14532D}
.cx-q-badge.q3{background:#FEF6E7;color:#C2410C}
.cx-q-badge.q4{background:#FDF2EE;color:#9A301F}
.cx-legend-row{display:flex;gap:14px;flex-wrap:wrap;font-size:11px;color:#475569;margin-top:10px}
.cx-legend-row span{display:inline-flex;align-items:center;gap:5px}
.cx-legend-row i{display:inline-block;width:10px;height:10px;border-radius:3px}
.cx-footnote-inline{font-size:11.5px;color:#64748B;margin:10px 0 0}

/* Bottom Progress Stepper */
.cx-stepper{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-top:18px;padding-top:14px;border-top:1px solid #DCE5E3;overflow-x:auto}
.cx-step-btn{display:inline-flex;align-items:center;gap:8px;border:0;background:transparent;cursor:pointer;padding:8px 10px 10px;border-bottom:3px solid transparent;color:#64748B;font-family:inherit;font-size:12.5px;font-weight:700;white-space:nowrap;transition:.15s}
.cx-step-btn:hover{color:#113933}
.cx-step-btn.active{color:#C2412D;border-bottom-color:#C2412D}
.cx-step-num{display:inline-flex;align-items:center;justify-content:center;width:28px;height:28px;border-radius:50%;background:#E2E8F0;color:#113933;font-size:12px;font-weight:800}
.cx-step-btn.active .cx-step-num{background:#C2412D;color:#FFFFFF}
.cx-step-line{flex:1;height:1px;border-top:1.5px dashed #CBD5E1;min-width:16px}

/* Dark Mode Overrides */
body.dark-mode .cx-exec-shell{background:#0F1B1A;border-color:#233B37;color:#E2ECE9}
body.dark-mode .cx-card,body.dark-mode .cx-kpi-card,body.dark-mode .cx-pillar-card,body.dark-mode .cx-scr-card,body.dark-mode .cx-copc-card,body.dark-mode .cx-dec-card,body.dark-mode .cx-aud-pills,body.dark-mode .cx-tool-btn{background:#162422;border-color:#294440;color:#E2ECE9}
body.dark-mode .cx-exec-header h2,body.dark-mode .cx-card-head h3,body.dark-mode .cx-sec-label,body.dark-mode .cx-kpi-value.ok{color:#A7E6D8}
body.dark-mode .cx-table tbody td{color:#D7E5E1;border-bottom-color:#233B37}
body.dark-mode .cx-callout{background:#2B1D1A;border-color:#6B2E22}
body.dark-mode .cx-callout-body p{color:#F1F5F9}
body.dark-mode .cx-story-card,body.dark-mode .cx-fo-box,body.dark-mode .cx-area-card{background:#162422;border-color:#294440;color:#E2ECE9}
body.dark-mode .cx-story-card p,body.dark-mode .cx-area-card p{color:#D7E5E1}
body.dark-mode .bi-takeaway-banner{background:#162D2A;border-color:#2A5C55;color:#E2ECE9}
body.dark-mode .bi-takeaway-banner p{color:#E2ECE9}
body.dark-mode .bi-sc-item.active{background:#163029;border-color:#32A89C}

/* Responsive Breakpoints */
@media(max-width:1180px){.cx-kpi-grid,.cx-copc-grid,.cx-fo-grid,.cx-area-grid{grid-template-columns:repeat(2,minmax(0,1fr))}.cx-move-grid{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:1050px){.bi-sc-layout,.cx-grid-2,.cx-scr-grid,.cx-dec-grid{grid-template-columns:1fr}}
@media(max-width:720px){.cx-exec-shell{padding:14px}.cx-kpi-grid,.cx-copc-grid,.cx-fo-grid,.cx-area-grid,.cx-proj-grid{grid-template-columns:1fr}.cx-stack-row{grid-template-columns:95px 1fr 68px}}
#printContainer{display:none;padding:24px;color:#111}
</style>
</head>
<body>

<!-- ==================== 1. SMART LOGIN VIEW ==================== -->
<div id="loginView" class="login-shell">
  <div class="login-aside">
    <div>
      <!--__BRAND_LOGO__-->
      <h1>Portal de Monitoria &amp; Gestão de Qualidade</h1>
      <p>Plataforma corporativa da Cajuí Fibra &amp; Cajuí Móvel para auditoria de atendimentos (Voz, WhatsApp e App), devolutivas, contestações e acompanhamento de produtividade.</p>
      <div class="login-highlights">
        <div class="highlight-card">
          <svg class="icon" viewBox="0 0 24 24"><rect x="3" y="11" width="18" height="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>
          <div><b>Permissões Automáticas por Cargo</b><br>O sistema reconhece automaticamente seu perfil (Coordenação, Analista, Monitor, Supervisor ou Agente) no login.</div>
        </div>
        <div class="highlight-card">
          <svg class="icon" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
          <div><b>Anexo de Voz (.wav) e Chat (.txt/.json)</b><br>Envie a gravação ou conversa, visualize a transcrição instantânea e conte com o Assistente IA sob demanda.</div>
        </div>
        <div class="highlight-card">
          <svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          <div><b>Produtividade &amp; Feedback Transparente</b><br>Cronômetro por monitoria, ficha aberta para o agente, contestação campo a campo e aprovação por senha única.</div>
        </div>
      </div>
    </div>
    <div style="font-size:11.5px;color:#8BA8A4">Cajuí QA · Central de Relacionamento Aracati · Ambiente Corporativo · v16.0</div>
  </div>

  <div class="login-main">
    <div class="login-card">
      <h2>Entrar no Cajuí QA</h2>
      <p class="subtitle">Escolha o ambiente de entrada e informe seu e-mail institucional.</p>

      <div class="portal-switch">
        <button type="button" class="portal-option active" id="optAdmin" onclick="selectPortalMode('admin')">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
          Admin
        </button>
        <button type="button" class="portal-option" id="optAgent" onclick="selectPortalMode('agent')">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
          Agente
        </button>
      </div>

      <form onsubmit="handleLogin(event)">
        <div class="field">
          <label>E-mail Institucional ou Matrícula</label>
          <input id="loginIdentifier" required placeholder="nome.sobrenome@cajuifibra.com.br" autocomplete="username">
        </div>
        <div class="field">
          <label>Senha</label>
          <input id="loginPassword" type="password" required placeholder="Digite sua senha" autocomplete="current-password">
        </div>
        <div class="field">
          <label>Verificação de Segurança</label>
          <div class="captcha-row">
            <div class="captcha-display" id="captchaDisplay">----</div>
            <button type="button" class="btn btn-ghost btn-sm" onclick="refreshCaptcha()" title="Gerar novo código">
              <svg class="icon icon-sm" viewBox="0 0 24 24"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>
            </button>
            <input id="loginCaptcha" required placeholder="Digite o código" style="text-transform:uppercase">
          </div>
        </div>
        <div id="loginError" style="color:var(--danger);font-size:12px;font-weight:600;margin-bottom:10px" class="hidden"></div>
        <button type="submit" class="btn" style="width:100%;padding:12px">
          <svg class="icon" viewBox="0 0 24 24"><path d="M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4"/><polyline points="10 17 15 12 10 7"/><line x1="15" y1="12" x2="3" y2="12"/></svg>
          Acessar Portal
        </button>
      </form>
      <div style="margin-top:16px;padding-top:12px;border-top:1px solid var(--border);font-size:11.5px;color:var(--text-muted);text-align:center">
        Acesso restrito a colaboradores autorizados · Cajuí Fibra &amp; Móvel
      </div>
    </div>
  </div>
</div>

<!-- ==================== 2. AUTHENTICATED WEBSITE APPLICATION ==================== -->
<div id="appView" class="app-shell hidden">
  <div class="top-hover-sensor" title="Passe o mouse para revelar a barra de navegação"></div>
  <nav class="site-navbar" id="siteNavbar">
    <div class="nav-brand" onclick="navigateTo('home')" title="Ir para Início">
      <!--__BRAND_LOGO__-->
      <span class="nav-brand-tag">Cajuí QA</span>
    </div>

    <div class="top-nav-menu" id="topNavMenu"></div>

    <div class="nav-right">
      <select id="langSelect" class="nav-lang-select" onchange="setPortalLang(this.value)" aria-label="Idioma">
        <option value="pt">PT-BR</option>
        <option value="en">EN</option>
        <option value="es">ES</option>
      </select>
      <button type="button" id="themeToggleBtn" class="nav-icon-btn" onclick="toggleTheme()" title="Alternar Modo Claro / Noturno">
        <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>
        <span id="themeToggleLabel">Noturno</span>
      </button>
      <button type="button" id="soundToggleBtn" class="nav-icon-btn" onclick="toggleSoundAlerts()" title="Ativar ou silenciar bipes de alerta (áudio carregado e monitoria enviada)">
        <svg class="icon icon-sm" id="soundToggleIcon" viewBox="0 0 24 24"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/></svg>
        <span id="soundToggleLabel">Som</span>
      </button>
      <button type="button" id="topbarAutoHideBtn" class="nav-icon-btn" onclick="toggleTopbarAutoHide()" title="Alternar barra translúcida fixa ou auto-ocultar ao passar o mouse">
        <svg class="icon icon-sm" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/></svg>
      </button>
      <button type="button" id="navSettingsGearBtn" class="nav-icon-btn hidden" onclick="navigateTo('settings')" title="Configurações de Página &amp; Metas">
        <svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>
      </button>
      <div class="top-nav-item">
        <button type="button" class="profile-pill" onclick="navigateTo('profile')" title="Meu Perfil &amp; Preferências">
          <span class="avatar-circle" id="navAvatarCircle">QA</span>
          <span class="profile-pill-meta">
            <strong id="navUserName">-</strong>
            <small id="navUserRole">-</small>
          </span>
        </button>
        <div class="nav-dropdown" style="right:0;left:auto;min-width:210px">
          <button type="button" class="nav-drop-btn" onclick="navigateTo('profile')">
            <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
            Meu Perfil &amp; Foto
          </button>
          <button type="button" class="nav-drop-btn" onclick="navigateTo('settings')">
            <svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M12 1v6m0 6v6"/></svg>
            Configurações de Página
          </button>
          <button type="button" class="nav-drop-btn" onclick="handleLogout()" style="color:#F5B7B7">
            <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><polyline points="16 17 21 12 16 7"/><line x1="21" y1="12" x2="9" y2="12"/></svg>
            Sair da conta
          </button>
        </div>
      </div>
    </div>
  </nav>

  <div class="main-column">
    <header class="sub-header">
      <h1 id="pageTitle">Início</h1>
      <div class="topbar-actions">
        <span id="autosavePill" class="draft-pill hidden">Rascunho salvo</span>
        <div id="stopwatchBadge" class="stopwatch-pill hidden">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          <span id="stopwatchLabel">00:00</span>
        </div>
        <div class="util-group" title="Leitura e Tela">
          <button type="button" class="util-btn" onclick="adjustFontSize(-1)" title="Diminuir fonte">A-</button>
          <button type="button" class="util-btn" onclick="adjustFontSize(1)" title="Aumentar fonte">A+</button>
          <button type="button" class="util-btn" onclick="toggleFullscreen()" title="Tela cheia">
            <svg class="icon icon-sm" viewBox="0 0 24 24"><polyline points="15 3 21 3 21 9"/><polyline points="9 21 3 21 3 15"/><line x1="21" y1="3" x2="14" y2="10"/><line x1="3" y1="21" x2="10" y2="14"/></svg>
          </button>
        </div>
        <button id="topNewBtn" class="btn hidden" onclick="navigateTo('new-evaluation')">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
          <span id="topNewBtnLabel">Nova Monitoria</span>
        </button>
      </div>
    </header>

    <main class="main-content">
      <section id="view-home" class="hidden"></section>
      <section id="view-ai-qa" class="hidden"></section>

      <!-- NEW / EDIT EVALUATION WIZARD -->
      <section id="view-new-evaluation" class="hidden">
        <div id="draftRestoredBar" class="card hidden" style="padding:12px 16px;background:var(--brand-tint);border-color:var(--brand-primary);display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap">
          <span style="font-size:12.5px;font-weight:600;color:var(--sidebar-bg)">Rascunho em andamento recuperado automaticamente (salvamento automático ativo).</span>
          <button type="button" class="btn btn-secondary btn-sm" onclick="discardDraftAndRestart()">Descartar rascunho &amp; começar nova</button>
        </div>
        <div class="stepper">
          <div class="step-item active" id="stepChip1"><span class="step-num">1</span>Escolher Ficha</div>
          <div class="step-item" id="stepChip2"><span class="step-num">2</span>Dados &amp; Áudio/Chat</div>
          <div class="step-item" id="stepChip3"><span class="step-num">3</span>Revisar Transcrição</div>
          <div class="step-item" id="stepChip4"><span class="step-num">4</span>Avaliar &amp; Finalizar</div>
        </div>

        <div id="wizardStep1">
          <div class="card">
            <div class="card-header">
              <h2><svg class="icon" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>Selecione a ficha que deseja aplicar</h2>
              <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap">
                <span style="font-size:12px;color:var(--text-muted)">Conformidade LGPD / Anatel / CDC em todas as fichas</span>
                <button type="button" id="step1ManageScorecardsBtn" class="btn btn-secondary btn-sm hidden" onclick="navigateTo('scorecards')">+ Criar / Editar Fichas</button>
              </div>
            </div>
            <div class="grid-3" id="scorecardsGrid"></div>
          </div>
        </div>

        <div id="wizardStep2" class="hidden">
          <div class="card">
            <div class="card-header">
              <h2><svg class="icon" viewBox="0 0 24 24"><path d="M16 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="8.5" cy="7" r="4"/><line x1="20" y1="8" x2="20" y2="14"/><line x1="23" y1="11" x2="17" y2="11"/></svg>Identificação do Atendimento · <span id="selectedScorecardTitle" style="color:var(--brand-dark)"></span></h2>
              <button class="btn btn-ghost btn-sm" onclick="setWizardStep(1)">Trocar ficha</button>
            </div>

            <div class="dropzone" id="mediaDropzone" onclick="document.getElementById('mediaFileInput').click()">
              <input type="file" id="mediaFileInput" class="hidden" accept=".wav,.mp3,.m4a,.ogg,.webm,.txt,.json" onchange="handleMediaUpload(this.files[0])">
              <div id="dropzoneIdleContent">
                <svg class="icon icon-lg" style="color:var(--brand-dark)" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/></svg>
                <strong id="dropzoneTitle">Clique ou arraste aqui a gravação (.wav/.mp3/.m4a) ou conversa de chat (.txt/.json)</strong>
                <span id="dropzoneSubtitle">Áudios passam por Speech-to-Text real da IA configurada (Groq Whisper / Gemini / Local).</span>
              </div>
              <div id="dropzoneLoadingContent" class="upload-loader hidden">
                <div class="wave-bars"><span></span><span></span><span></span><span></span><span></span></div>
                <strong id="uploadLoadingTitle" style="margin-top:0">Carregando e transcrevendo áudio...</strong>
                <div class="upload-progress-track"><div class="upload-progress-bar"></div></div>
                <span id="uploadLoadingSubtitle">Processando arquivo · 00:00</span>
              </div>
            </div>
            <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap;margin-top:10px">
              <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                <button type="button" class="btn btn-secondary btn-sm" id="micRecordBtn" onclick="toggleMicRecording()">
                  <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" y1="19" x2="12" y2="23"/><line x1="8" y1="23" x2="16" y2="23"/></svg>
                  Gravar Áudio pelo Microfone (Teste STT Real)
                </button>
                <span id="sttEngineBadge" class="badge hidden"></span>
              </div>
              <span id="aiStatusHint" style="font-size:11.5px;color:var(--text-muted)"></span>
            </div>

            <div style="margin-top:20px" class="grid-3">
              <div class="field" style="grid-column:1/-1">
                <label>Buscar Colaborador Cajuí (digite Nome, E-mail Institucional ou Matrícula)</label>
                <input id="agentSearchInput" list="agentDatalist" placeholder="Digite nome completo, e-mail @cajuifibra.com.br ou matrícula..." oninput="handleAgentSearch()" onchange="handleAgentSearch()">
                <datalist id="agentDatalist"></datalist>
              </div>
              <div class="field">
                <label>Matrícula do Operador</label>
                <input id="inputEmployeeId" placeholder="Ex.: AG009" oninput="lookupAgentById()">
              </div>
              <div class="field">
                <label>Nome Completo do Operador</label>
                <input id="inputAgentName" placeholder="Preenchido automaticamente">
              </div>
              <div class="field">
                <label>E-mail Institucional</label>
                <input id="inputAgentEmail" readonly style="background:#F7FAF9" placeholder="nome.sobrenome@cajuifibra.com.br">
              </div>
              <div class="field">
                <label>Supervisor</label>
                <input id="inputSupervisor" placeholder="Preenchido automaticamente">
              </div>
              <div class="field">
                <label>Turno / Habilidade</label>
                <input id="inputShiftSkill" readonly style="background:#F7FAF9" placeholder="Preenchido automaticamente">
              </div>
              <div class="field">
                <label>Canal do Atendimento</label>
                <select id="inputChannel">
                  <option value="Voz">Telefone / Voz (Genesys)</option>
                  <option value="WhatsApp">WhatsApp (Blip)</option>
                  <option value="Chat (site e app)">Chat do Site / App (Blip)</option>
                  <option value="E-mail">E-mail</option>
                  <option value="Público">Reclame Aqui / Redes Sociais</option>
                  <option value="Órgãos">Anatel / Procon / consumidor.gov.br</option>
                  <option value="Bot Caju">Assistente Virtual Caju (IA)</option>
                  <option value="Tela (Genesys/IXC)">Tela / Sessão Silenciosa (Genesys/IXC)</option>
                </select>
              </div>
              <div class="field">
                <label>Produto / Plano Oficial</label>
                <select id="inputProduct">
                  <option value="Cajuí Fibra · 500 Mega (R$ 79,90)">Cajuí Fibra · 500 Mega (R$ 79,90)</option>
                  <option value="Cajuí Fibra · 700 Mega (R$ 89,90)">Cajuí Fibra · 700 Mega (R$ 89,90)</option>
                  <option value="Cajuí Fibra · 1 Giga (R$ 99,90)">Cajuí Fibra · 1 Giga (R$ 99,90)</option>
                  <option value="Cajuí Fibra · 1,5 Giga (R$ 119,90)">Cajuí Fibra · 1,5 Giga (R$ 119,90)</option>
                  <option value="Cajuí Móvel · 10 GB (+R$ 29,90)">Cajuí Móvel · 10 GB (+R$ 29,90)</option>
                  <option value="Cajuí Móvel · 25 GB (+R$ 39,90)">Cajuí Móvel · 25 GB (+R$ 39,90)</option>
                  <option value="Cajuí Móvel · 40 GB (+R$ 49,90)">Cajuí Móvel · 40 GB (+R$ 49,90)</option>
                  <option value="Cajuí Móvel · 100 GB (+R$ 79,90)">Cajuí Móvel · 100 GB (+R$ 79,90)</option>
                  <option value="Combo Fibra + Cajuí Móvel">Combo Fibra + Cajuí Móvel</option>
                  <option value="Cajuí Fibra">Cajuí Fibra (Geral / Sem plano definido)</option>
                </select>
              </div>
              <div class="field">
                <label>ID do Cliente</label>
                <input id="inputCustomerId" placeholder="Ex.: CLI251442">
              </div>
              <div class="field">
                <label>Nome do Cliente</label>
                <input id="inputCustomerName" placeholder="Nome do titular">
              </div>
              <div class="field">
                <label>Protocolo</label>
                <input id="inputProtocol" placeholder="Número do protocolo">
              </div>
              <div class="field">
                <label>Data do Contato</label>
                <input id="inputContactDate" type="date">
              </div>
              <div class="field">
                <label>Horário do Contato <span id="shiftWindowHint" style="font-weight:500;color:var(--brand-dark);text-transform:none"></span></label>
                <input id="inputContactTime" type="time" onchange="checkShiftTimeConsistency(); saveDraft();" oninput="checkShiftTimeConsistency()">
                <div id="shiftTimeWarning" class="shift-warn hidden"></div>
              </div>
            </div>

            <div id="agentKpisStripStep2" class="hidden" style="margin-top:12px"></div>

            <div style="display:flex;justify-content:flex-end;gap:10px;margin-top:10px;flex-wrap:wrap">
              <button class="btn btn-ghost" onclick="setWizardStep(1)">Voltar</button>
              <button class="btn btn-secondary" onclick="openEvaluationWorkspace()">Ir Direto para Ficha</button>
              <button class="btn" onclick="openTranscriptReviewStep()">
                Revisar Transcrição &amp; Analisar com IA
                <svg class="icon icon-sm" viewBox="0 0 24 24"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg>
              </button>
            </div>
          </div>
        </div>

        <div id="wizardStepReview" class="hidden">
          <div class="card">
            <div class="card-header">
              <div>
                <h2><svg class="icon" viewBox="0 0 24 24"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>Passo 3 · Revisar &amp; Corrigir Transcrição antes da Análise da IA</h2>
                <span style="font-size:12px;color:var(--text-muted)">Corrija falantes, palavras, minutagens ou divida frases agora — a IA só vai auditar a ficha depois que você confirmar abaixo.</span>
              </div>
              <div style="display:flex;gap:8px;flex-wrap:wrap">
                <button type="button" class="btn btn-secondary btn-sm" onclick="triggerReplaceMedia()">Trocar / Anexar Áudio ou Chat</button>
                <button type="button" class="btn btn-ghost btn-sm" onclick="addTranscriptTurn()">+ Adicionar Fala</button>
              </div>
            </div>

            <div id="reviewAudioBox" class="audio-player-box hidden" style="margin-bottom:12px">
              <div style="font-size:11.5px;color:var(--brand-primary);font-weight:700;display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap">
                <span id="reviewAudioFileName">Gravação anexada</span>
                <div style="display:flex;gap:5px">
                  <button type="button" class="speed-btn" onclick="setReviewAudioSpeed(1)">1.0x</button>
                  <button type="button" class="speed-btn" onclick="setReviewAudioSpeed(1.25)">1.25x</button>
                  <button type="button" class="speed-btn" onclick="setReviewAudioSpeed(1.5)">1.5x</button>
                  <button type="button" class="speed-btn" onclick="setReviewAudioSpeed(2)">2.0x</button>
                </div>
              </div>
              <audio id="reviewAudioPlayer" controls></audio>
            </div>

            <div id="silenceTelemetryReview" class="hidden" style="margin-bottom:12px"></div>

            <div class="field" style="margin-bottom:10px">
              <label>Nota opcional sobre erro de transcrição (salva no log de melhoria de STT)</label>
              <input id="reviewSttIssueNote" placeholder="Ex.: falante trocado nos primeiros 30s, nome do cliente corrigido...">
            </div>

            <div id="reviewTranscriptStream" class="transcript-stream" style="max-height:420px;margin-bottom:14px"></div>

            <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap">
              <button type="button" class="btn btn-ghost" onclick="setWizardStep(2)">Voltar aos dados</button>
              <div style="display:flex;gap:8px;flex-wrap:wrap">
                <button type="button" class="btn btn-secondary" onclick="confirmTranscriptAndOpenEvaluation(false)">Pular IA &amp; Avaliar Manualmente →</button>
                <button type="button" class="btn" id="confirmReviewAiBtn" onclick="confirmTranscriptAndOpenEvaluation(true)">
                  <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10.7l-5.2 2.4L12 19l-2.8-5.9L4 10.7l6.1-1.9Z"/></svg>
                  Confirmar Transcrição &amp; Analisar com IA →
                </button>
              </div>
            </div>
          </div>
        </div>

        <div id="wizardStep3" class="hidden">
          <div class="eval-layout">
            <div class="sticky-panel">
              <div class="card" style="margin-bottom:0">
                <div class="card-header" style="margin-bottom:10px">
                  <h2 style="font-size:14px"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>Registro do Contato</h2>
                  <div style="display:flex;gap:5px;flex-wrap:wrap">
                    <button class="btn btn-ghost btn-sm" onclick="filterTranscript('all')">Tudo</button>
                    <button class="btn btn-ghost btn-sm" onclick="filterTranscript('speech')">Falas</button>
                    <button class="btn btn-ghost btn-sm" onclick="filterTranscript('system')">Sistema</button>
                    <button class="btn btn-secondary btn-sm" onclick="triggerReplaceMedia()" title="Anexar ou substituir gravação/chat">Trocar / Anexar Áudio</button>
                    <button class="btn btn-ai btn-sm" id="toggleEditTranscriptBtn" onclick="toggleTranscriptEditMode()">Corrigir / Reportar Erro</button>
                  </div>
                </div>
                <div id="silenceTelemetryStep4" class="hidden" style="margin-bottom:8px"></div>
                <div id="transcriptEditTools" class="hidden" style="background:#FAF9FF;border:1px solid #D5CCF8;border-radius:10px;padding:10px 12px;margin-bottom:10px;font-size:11.5px">
                  <div style="font-weight:700;color:var(--ai-accent);margin-bottom:6px">Modo de Correção de Transcrição · Troque falante (Operador/Cliente/Terceiro), edite ou use <code>|</code> + "Dividir" para separar frases</div>
                  <div style="display:flex;gap:8px;flex-wrap:wrap">
                    <input id="sttIssueNote" placeholder="Descreva o erro (opcional, ex.: falante trocado ou nome incorreto)..." style="flex:1;min-width:190px;padding:6px 9px;border:1px solid #D5CCF8;border-radius:8px;font-size:12px">
                    <button type="button" class="btn btn-ai" onclick="submitTranscriptCorrectionAndReanalyze()">Reportar &amp; Reanalisar com IA</button>
                  </div>
                </div>
                <div id="contactMetaSummary" style="font-size:12px;color:var(--text-muted);margin-bottom:10px"></div>
                <div id="audioPlayerContainer" class="audio-player-box hidden" style="margin-bottom:10px">
                  <div style="font-size:11.5px;color:var(--brand-primary);font-weight:700;display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap">
                    <span style="display:flex;align-items:center;gap:6px">
                      <svg class="icon icon-sm" viewBox="0 0 24 24"><polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/></svg>
                      <span id="audioFileName">Gravação anexada</span>
                    </span>
                    <span id="audioListenGate" class="listen-gate">Áudio ouvido: 0% · obrigatório 1x</span>
                  </div>
                  <audio id="audioPlayer" controls></audio>
                  <div class="speed-bar">
                    <div style="display:flex;align-items:center;gap:5px">
                      <span style="font-size:10.5px;color:#B8CCC9;font-weight:600">Velocidade:</span>
                      <button type="button" class="speed-btn active" data-speed="1" onclick="setAudioSpeed(1)">1.0x</button>
                      <button type="button" class="speed-btn" data-speed="1.25" onclick="setAudioSpeed(1.25)">1.25x</button>
                      <button type="button" class="speed-btn" data-speed="1.5" onclick="setAudioSpeed(1.5)">1.5x</button>
                      <button type="button" class="speed-btn" data-speed="2" onclick="setAudioSpeed(2)">2.0x</button>
                    </div>
                    <span style="font-size:10.5px;color:#B8CCC9">Clique em <b>[MM:SS]</b> na transcrição para pular</span>
                  </div>
                </div>
                <div id="transcriptStream" class="transcript-stream"></div>
              </div>

              <div class="copilot-panel" id="copilotPanel">
                <div class="copilot-header">
                  <span style="display:flex;align-items:center;gap:6px">
                    <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10.7l-5.2 2.4L12 19l-2.8-5.9L4 10.7l6.1-1.9Z"/></svg>
                    Assistente IA do Monitor (chat contínuo)
                  </span>
                  <div style="display:flex;gap:6px;flex-wrap:wrap">
                    <button type="button" class="btn btn-ai btn-sm" style="padding:3px 9px;font-size:10.5px" onclick="runAiAndMarkErrorsOnForm()">✨ IA: Marcar Erros</button>
                    <button type="button" class="btn btn-secondary btn-sm" style="padding:3px 9px;font-size:10.5px" onclick="resetAllItemsToCompliant()" title="Desmarcar erros e classificar como 100% Conforme (Sem Desvio)">✓ Sem Erros (100)</button>
                    <button type="button" class="btn btn-ghost btn-sm" style="padding:3px 8px;font-size:10.5px" onclick="clearCopilotChat()">Limpar</button>
                  </div>
                </div>
                <div id="copilotThread" class="copilot-thread">
                  <div style="font-size:12px;color:var(--text-muted);text-align:center;padding:16px 8px">Faça perguntas em sequência sobre o contato anexado. O histórico fica mantido nesta monitoria.</div>
                </div>
                <div class="copilot-prompts">
                  <button type="button" class="prompt-chip" onclick="askCopilot('Resuma o que aconteceu no contato')">Resumir</button>
                  <button type="button" class="prompt-chip" onclick="askCopilot('Quais erros foram observados nesse contato?')">Tem erros?</button>
                  <button type="button" class="prompt-chip" onclick="askCopilot('O operador pediu CSAT?')">Pediu CSAT?</button>
                  <button type="button" class="prompt-chip" onclick="askCopilot('Houve confirmação ativa LGPD?')">Checar LGPD</button>
                  <button type="button" class="prompt-chip" onclick="askCopilot('Há indício de NCG ou violação Anatel?')">Checar NCG</button>
                </div>
                <div style="display:flex;gap:8px">
                  <input id="copilotQuestion" placeholder="Digite sua pergunta sobre o contato..." style="flex:1;padding:9px 11px;border:1px solid #D5CCF8;border-radius:10px;font-size:12.5px" onkeydown="if(event.key==='Enter'){event.preventDefault();askCopilot();}">
                  <button type="button" class="btn btn-ai" style="padding:8px 14px" onclick="askCopilot()">Enviar</button>
                </div>
              </div>
            </div>

            <div>
              <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:10px">
                <button type="button" id="aboveTargetBtn" class="above-target-pill" onclick="toggleAboveTarget()" title="Marcar este atendimento como destaque acima da meta">
                  <svg class="icon icon-sm" viewBox="0 0 24 24"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                  <span id="aboveTargetLabel">Marcar Acima da Meta</span>
                </button>
                <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                  <button type="button" class="btn btn-ghost btn-sm" onclick="openAiCalibrationModal()" title="Reportar falso positivo, erro ou sugerir regra para calibração da IA">
                    <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/></svg>
                    Reportar / Sugerir Regra IA
                  </button>
                  <label class="ai-toggle-pill" title="Marque ou desmarque para ativar/ocultar alertas, sugestões e chat da IA">
                    <input type="checkbox" id="aiAssistToggle" checked onchange="toggleAiAssist(this.checked)">
                    <span>Ajuda da IA ativa</span>
                  </label>
                </div>
              </div>
              <div id="aiCriticalAlertsBanner" class="alert-critical-banner hidden"></div>
              <div class="score-summary" id="scoreSummaryBox">
                <div>
                  <div style="font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:#9FCBC5" id="scorecardHeaderLabel">Ficha</div>
                  <div style="font-size:14px;font-weight:700;margin-top:2px" id="scoreStatusLabel">Em preenchimento</div>
                  <label id="ncgZeroChoiceBar" class="hidden" style="display:inline-flex;align-items:center;gap:6px;margin-top:6px;font-size:11.5px;color:#FFE28A;cursor:pointer;font-weight:600">
                    <input type="checkbox" id="overrideApplyZeroChk" checked onchange="recalculateScore()">
                    <span>Aplicar zeramento (0 pts) nesta NCG (desmarque para manter nota parcial · preferência do seu perfil)</span>
                  </label>
                </div>
                <div class="score-value" id="scoreNumericValue">100</div>
              </div>

              <div id="confidentialBarStep3" class="confidential-bar hidden">
                <div>
                  <strong style="color:var(--danger);font-size:12.5px">Monitoria Sigilosa · Controle de Compliance &amp; Tela</strong>
                  <div style="font-size:11.5px;color:var(--text-muted)">Quando marcada como sigilosa, esta avaliação fica restrita a Qualidade/Coordenação e NÃO aparece no portal do agente.</div>
                </div>
                <label style="display:inline-flex;align-items:center;gap:6px;font-size:12px;font-weight:700;color:var(--danger);cursor:pointer;white-space:nowrap">
                  <input type="checkbox" id="inputIsConfidential" onchange="saveDraft()"> Manter sigilosa (oculta para o agente)
                </label>
              </div>

              <div id="agentKpisStripStep3" class="hidden"></div>

              <div id="fcrDetailsCard" class="card hidden" style="border-left:4px solid var(--brand-dark)">
                <div class="card-header" style="margin-bottom:10px">
                  <h2 style="font-size:13.5px"><svg class="icon icon-sm" viewBox="0 0 24 24"><polyline points="1 4 1 10 7 10"/><path d="M3.51 15a9 9 0 1 0 2.13-9.36L1 10"/></svg>Dados da Rechamada · 1º Contato Avaliado (Chamada 1) → Retorno ≤ 24h (Chamada 2)</h2>
                  <div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap">
                    <button type="button" class="btn btn-secondary btn-sm" onclick="autoLookupFcrReturnContact(false)">Localizar 2º Contato (Retorno) Automático</button>
                    <span class="badge badge-voice">Obrigatório em FCR 24h</span>
                  </div>
                </div>
                <div class="grid-3">
                  <div class="field"><label>Protocolo do 1º Atendimento (Avaliado Agora)</label><input id="fcrFirstProtocol" readonly style="background:#F7FAF9" placeholder="Preenchido com o protocolo anexado" oninput="saveDraft()"></div>
                  <div class="field"><label>Protocolo do 2º Atendimento (Rechamada ≤24h)</label><input id="fcrSecondProtocol" placeholder="Localizado automático ou digite o nº" oninput="saveDraft()"></div>
                  <div class="field"><label>Quartil de Rechamada (1º Operador)</label><select id="fcrQuartile" onchange="saveDraft()"><option>Q1</option><option>Q2</option><option>Q3</option><option>Q4</option></select></div>
                  <div class="field"><label>Intervalo até a Rechamada (≤24h)</label><select id="fcrInterval" onchange="saveDraft()"><option>Menor que 1h</option><option>Entre 1h e 6h</option><option>Entre 6h e 12h</option><option>Entre 12h e 18h</option><option>Entre 18h e 24h</option></select></div>
                  <div class="field"><label>Cliente rechamou pelo mesmo motivo?</label><select id="fcrSameReason" onchange="saveDraft()"><option>Sim</option><option>Não</option></select></div>
                  <div class="field"><label>Resolvido na rechamada (2º atendimento)?</label><select id="fcrResolvedSecond" onchange="saveDraft()"><option>Sim</option><option>Não</option><option>Escalonado L2/L3</option><option>OS aberta</option></select></div>
                  <div class="field"><label>Canal do 2º Atendimento (Retorno)</label><select id="fcrSecondChannel" onchange="saveDraft()"><option>Voz</option><option>WhatsApp</option><option>Chat (site e app)</option><option>E-mail</option><option>Reclame Aqui / Órgãos</option></select></div>
                  <div class="field" style="grid-column:span 2"><label>Causa Raiz da Rechamada (Por que o 1º contato gerou retorno?)</label><input id="fcrRootCause" placeholder="Ex.: 1º operador não consultou Zabbix (saturação OLT Mossoró) e apenas mandou reiniciar ONT" oninput="saveDraft()"></div>
                </div>
                <div class="field" style="margin-bottom:0">
                  <label>Resumo da Jornada (1º Contato Avaliado → 2º Contato Rechamada)</label>
                  <textarea id="fcrJourneySummary" rows="2" placeholder="Descreva o que foi feito neste 1º atendimento, por que o cliente retornou em <24h e o desfecho da rechamada..." oninput="saveDraft()"></textarea>
                </div>
              </div>

              <div id="sectionsContainer"></div>

              <div class="card">
                <div class="card-header" style="margin-bottom:12px">
                  <h2 style="font-size:13.5px" id="classificationCardTitle"><svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 1 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-4 0v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 1 1-2.83-2.83l.06-.06a1.65 1.65 0 0 0 .33-1.82 1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1 0-4h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 1 1 2.83-2.83l.06.06a1.65 1.65 0 0 0 1.82.33H9a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 4 0v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 1 1 2.83 2.83l-.06.06a1.65 1.65 0 0 0-.33 1.82V9c.26.6.85 1 1.51 1H21a2 2 0 0 1 0 4h-.09a1.65 1.65 0 0 0-1.51 1z"/></svg>Classificação Operacional &amp; Causa Raiz</h2>
                </div>
                <div class="grid-2">
                  <div class="field"><label><span id="classificationPrimaryLabel">Pilar de Responsabilidade</span> <span id="pillarRequiredHint" style="color:var(--danger);font-weight:700"></span></label><select id="inputPillar" onchange="updateCauseReasonOptions(); saveDraft();"></select></div>
                  <div class="field"><label id="classificationReasonLabel">Motivo Principal</label><select id="inputCauseReason" onchange="updateCauseSubreasonOptions(); saveDraft();"></select></div>
                  <div class="field"><label id="classificationSubreasonLabel">Submotivo Detalhado</label><select id="inputCauseSubreason" onchange="saveDraft()"></select></div>
                  <div class="field"><label>Palitagem / Tabulação no Sistema</label><select id="inputTabulation" onchange="saveDraft()"><option>Correta</option><option>Incorreta</option><option>Ausente</option></select></div>
                  <div class="field"><label>Alçada do Operador (N1)</label><select id="inputTier1Scope" onchange="saveDraft()"><option>Sim</option><option>Não</option></select></div>
                  <div class="field"><label>Setor Envolvido</label><select id="inputDepartment" onchange="saveDraft()"><option>Só do Operador</option><option>Suporte Técnico (L2)</option><option>Financeiro (L2)</option><option>Vendas e Retenção (L2)</option><option>Ouvidoria e Casos Críticos (L3)</option><option>NOC / Engenharia de Rede (Zabbix)</option><option>Campo (Equipe Própria)</option><option>Campo (Terceirizada · Fibra Rápida)</option><option>Operação Cajuí Móvel</option></select></div>
                  <div class="field"><label>Convidou para pesquisa CSAT (1 a 5)?</label><select id="inputCsatInvited" onchange="saveDraft()"><option>Sim</option><option>Não</option></select></div>
                  <div class="field"><label>Erro Grave / Código NCG (se houver)</label><select id="inputManualNcg" onchange="recalculateScore(); saveDraft();"><option value="">Nenhum</option><option value="NCG-07">NCG-07 · Fraude / Vantagem Indevida / Religue fora KB-022 / Crédito Indevido</option><option value="NCG-08">NCG-08 · Quebra LGPD / Terceiro sem CPF / Confirmação Passiva</option><option value="NCG-03">NCG-03 · Fraude de Fila / Falsa Muda / Indução Nota 5 CSAT</option><option value="NCG-02">NCG-02 · Abandono na Linha / Silêncio &gt;60s</option><option value="NCG-01">NCG-01 · Call Drop (Desligamento Proposital)</option><option value="NCG-06">NCG-06 · Cramming / Produto ou Chip Sem Aceite / KB-032</option><option value="NCG-09">NCG-09 · Violação RGC Anatel / Barreira Cancelamento / KB-041</option><option value="NCG-11">NCG-11 · Ironia / Sarcasmo</option><option value="NCG-12">NCG-12 · Grosseria / Palavrão / Agressividade Verbal</option><option value="NCG-IA-01">NCG-IA-01 · Alucinação Crítica de IA</option></select></div>
                </div>
                <div class="field" style="margin-top:8px">
                  <label><span>Comentário de Causa Raiz (ACR)</span><button type="button" class="btn btn-ai" onclick="improveFieldWithAI('inputCauseComment','Comentário de Causa Raiz (ACR)')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10.7l-5.2 2.4L12 19l-2.8-5.9L4 10.7l6.1-1.9Z"/></svg>Sugerir / Melhorar</button></label>
                  <textarea id="inputCauseComment" rows="2" placeholder="Detalhe o motivo raiz que gerou o desvio, rechamada ou nota detratora..." oninput="saveDraft()"></textarea>
                </div>
              </div>

              <div class="card">
                <div class="card-header" style="margin-bottom:12px">
                  <h2 style="font-size:13.5px"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/></svg>Devolutiva &amp; Recado ao Operador</h2>
                </div>
                <div class="field">
                  <label><span>Pontos Fortes Observados</span><button type="button" class="btn btn-ai" onclick="improveFieldWithAI('inputStrengths','Pontos Fortes')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10.7l-5.2 2.4L12 19l-2.8-5.9L4 10.7l6.1-1.9Z"/></svg>Sugerir / Melhorar</button></label>
                  <textarea id="inputStrengths" rows="2" placeholder="Destaque o que foi bem conduzido neste atendimento..." oninput="saveDraft()"></textarea>
                </div>
                <div class="field">
                  <label><span>Oportunidades de Melhoria (Linguagem factual)</span><button type="button" class="btn btn-ai" onclick="improveFieldWithAI('inputImprovements','Oportunidades')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10.7l-5.2 2.4L12 19l-2.8-5.9L4 10.7l6.1-1.9Z"/></svg>Sugerir / Melhorar</button></label>
                  <textarea id="inputImprovements" rows="2" placeholder="Descreva objetivamente o que foi observado e o comportamento esperado..." oninput="saveDraft()"></textarea>
                </div>
                <div class="field">
                  <label><span>Recado Final para o Operador</span><button type="button" class="btn btn-ai" onclick="improveFieldWithAI('inputAgentMessage','Recado ao Operador')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10.7l-5.2 2.4L12 19l-2.8-5.9L4 10.7l6.1-1.9Z"/></svg>Sugerir / Melhorar</button></label>
                  <textarea id="inputAgentMessage" rows="3" placeholder="Escreva um recado direto e construtivo para o operador ler na ficha dele..." oninput="saveDraft()"></textarea>
                </div>
                <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;flex-wrap:wrap;margin-top:14px">
                  <button type="button" class="btn btn-ghost" onclick="setWizardStep(2)">Voltar aos dados</button>
                  <div style="display:flex;gap:8px;flex-wrap:wrap">
                    <button type="button" class="btn btn-ghost" onclick="cancelEvaluation()">Cancelar</button>
                    <button type="button" class="btn btn-secondary" id="saveAndSameBtn" onclick="submitEvaluation(true)">Finalizar &amp; Nova na mesma ficha</button>
                    <button type="button" class="btn" id="saveEvaluationBtn" onclick="submitEvaluation(false)">
                      <svg class="icon icon-sm" viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"/></svg>
                      Finalizar &amp; Registrar Monitoria
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section id="view-evaluations" class="hidden"></section>
      <section id="view-scorecards" class="hidden"></section>
      <section id="view-calibration" class="hidden"></section>
      <section id="view-analytics" class="hidden"></section>
      <section id="view-productivity" class="hidden"></section>
      <section id="view-profile" class="hidden"></section>
      <section id="view-settings" class="hidden"></section>
      <section id="view-users" class="hidden"></section>
      <section id="view-ai-settings" class="hidden"></section>
      <section id="view-ai-calibration" class="hidden"></section>
      <section id="view-audit-logs" class="hidden"></section>
      <section id="view-tutorial" class="hidden"></section>
    </main>
  </div>
</div>

<div id="pbiTooltip" class="pbi-tooltip"></div>

<div id="detailModal" class="modal-overlay hidden" onclick="if(event.target===this)closeModal()">
  <div class="modal-dialog" id="detailModalBody"></div>
</div>

<div id="aiBusyOverlay" class="ai-busy-overlay hidden">
  <div class="ai-busy-card">
    <div class="wave-bars"><span></span><span></span><span></span><span></span><span></span></div>
    <strong id="aiBusyTitle" style="font-size:15px">Processando com IA...</strong>
    <div class="upload-progress-track"><div class="upload-progress-bar"></div></div>
    <span id="aiBusySubtitle" style="font-size:12px;color:var(--text-muted)">Aguarde alguns instantes · 00:00</span>
  </div>
</div>

<div id="printContainer"></div>
<div class="toast" id="toastBanner"></div>

<script>
const state = {
  token: sessionStorage.getItem('cajui_qa_token') || '',
  portalMode: 'admin',
  user: null,
  scorecards: [],
  agents: [],
  evaluations: [],
  captchaCode: '',
  editingId: null,
  selectedScorecard: null,
  uploadedMedia: { url: '', filename: '', type: '', transcript: '', engine: '' },
  aiAnalysis: { customer_name: '', detected_reason: '', critical_alerts: [], suggested_items: [], suggested_pillar: '', suggested_cause_comment: '' },
  copilotHistory: [],
  aiAssistEnabled: true,
  isAboveTarget: false,
  pendingCalibrations: 0,
  transcriptEditMode: false,
  lastSavedEvalId: '',
  lastUsedScorecardId: '',
  currentWizardStep: 1,
  aiStatus: { provider: 'none', configured: false, kb_articles_indexed: 0 },
  currentAgentKpis: null,
  currentAgentPbi: null,
  selectedAgentShift: null,
  contactTimeImported: false,
  editingKpisInline: false,
  theme: localStorage.getItem('cajui_qa_theme') || 'light',
  lang: localStorage.getItem('cajui_qa_lang') || 'pt',
  fontScale: Number(localStorage.getItem('cajui_qa_font') || '100'),
  topbarMode: localStorage.getItem('cajui_qa_topbar_mode') || 'glass_clear',
  topbarAutoHide: localStorage.getItem('cajui_qa_topbar_mode') === 'translucent_autohide',
  soundEnabled: localStorage.getItem('cajui_qa_sound') !== '0',
  uploadTimer: null,
  busyTimer: null,
  settings: { voice_daily_goal: 20, chat_daily_goal: 30, monthly_workdays: 22, page_size: 20, topbar_mode: 'glass_clear' },
  analyticsFilters: { coordination: '', supervisor: '', site: '', modality: '', channel: '', product: '', scorecard_id: '', pillar: '', kpi_filter: '', above_target_only: '', ncg_only: '', quartile: '' },
  analyticsTab: 'overview',
  analyticsMatrix: { xKey: 'qa_score', yKey: 'csat', level: 'operator', quadrant: '' },
  analyticsEvoKpi: 'qa_score',
  analyticsCalFilter: 'all',
  analyticsScFilter: '',
  analyticsSim: { supervisor: '', kpi: 'qa_score', targetOp: '__Q4__', lift: 10 },
  analyticsKpiPeriod: 'mom',
  analyticsDiag: { audience: 'supervisor_single', coordination: '', supervisor: '', customEmail: '', customNote: '', diagStep: 'all', wfSource: 'human', editingHeadline: false },
  analyticsSelectedSc: '',
  analyticsCurated: { headlineByScope: {}, hypOverrides: {}, extraInsights: [], aiHistory: [] },
  lastAnalyticsData: null,
  calibrationTab: 'sessions',
  calibrationModelFilter: 'Todos',
  calibrationData: null,
  evalPage: 1,
  heartbeatTimer: null,
  audioPlaybackSpeed: 1,
  audioHeardSeconds: new Set(),
  audioListenedComplete: false,
  micTimer: null,
  micElapsedSec: 0,
  mediaRecorder: null,
  recordedChunks: [],
  itemAnswers: {},
  stopwatchSec: 0,
  stopwatchTimer: null,
};

const PILLAR_SCORECARDS = ['SC-FCR24', 'SC-CSAT', 'SC-TRANSFER'];
const FRAUD_SCORECARDS = ['SC-FRAUD', 'SC-SILENT-SCREEN'];
const EXCEPTIONAL_SCORECARDS = ['SC-EXCEPTIONAL'];

const CAUSE_TAXONOMY = {
  'Sem Desvio (Conforme)': { 'Atendimento conforme': ['Fluxo completo sem desvio'] },
  'Comportamento (Behavior)': {
    'Postura & Conduta': ['Palavrão / Agressividade verbal (NCG-12)', 'Ironia ou sarcasmo (NCG-11)', 'Tom frio / mecânico / pouco acolhedor', 'Impaciência ou interrupção do cliente'],
    'Transferência & Abandono': ['Transferência cega sem testes/contexto (KB-051)', 'Empurrou caso resolúvel em L1 para outra fila', 'Call drop / desligamento abrupto (NCG-01)', 'Abandono na linha >60s (NCG-02)', 'Fraude de fila / indução nota 5 CSAT (NCG-03)'],
    'Rito & Experiência': ['Abertura tardia >5s ou pediu dados antes de acolher', 'Não convidou para pesquisa CSAT (1 a 5)', 'Não realizou palitagem/registro (Ausente)', 'Não validou solução junto ao cliente'],
  },
  'Conhecimento (Knowledge)': {
    'Falha de Diagnóstico Técnico': ['Não consultou histórico 30d / IXC', 'Não verificou Painel Zabbix/NOC (queda massiva)', 'Abriu OS improdutiva sem testes básicos', 'Não orientou 2.4 GHz vs 5 GHz / posicionamento'],
    'Falha de Regra / Informação': ['Informação incorreta sobre fatura / multa / prazo', 'Falha na regra de desbloqueio KB-022 / renegociação KB-023', 'Confirmação passiva / terceiro sem CPF — LGPD (NCG-08)', 'Barreira ao cancelamento — RGC Anatel (NCG-09)', 'Transferência para fila incorreta (ping-pong)'],
    'Falha Comercial / Retenção': ['Inclusão de produto/chip sem aceite (NCG-06)', 'Escondeu o que não melhora no upgrade — Wi-Fi/ping/cabo 940M (KB-032)', 'Escondeu opção de plano menor mais barato (KB-041)', 'Não verificou troca da ONT Nexon N1 para >= 1 Giga'],
  },
  'Processo & Regra de Negócio': {
    'Fluxo de Espera / Teste Orientado': ['Cliente orientado a aguardar prazo/teste e retornar se persistir', 'Prazo de compensação bancária / desbloqueio / OS dentro da regra', 'Transferência obrigatória prevista em KB (alçada L2/L3)'],
    'Gap de Base de Conhecimento': ['Cenário sem artigo publicado na KB (Gap)', 'Artigo desatualizado ou sem alçada N1', 'Falta de fluxo para Agente Pessoal de IA'],
    'Política & Regra Comercial': ['Cobrança, multa ou fidelidade devida conforme contrato', 'Prazo oficial acima da expectativa do cliente', 'Dependência de aprovação L2 / Ouvidoria (L3)'],
  },
  'Ferramenta': {
    'Áudio, Telefonia & Headset (Genesys)': [
      'Erro / defeito no headset do operador (chiado, microfone falhando ou mudo)',
      'Ligação muda ou com ruídos / estática / picotes impedindo comunicação',
      'Queda técnica na chamada ou erro de roteamento na URA Genesys',
    ],
    'Sistemas, CRM & Indisponibilidade Sistêmica': [
      'Indisponibilidade sistêmica geral (queda de sistemas)',
      'Erro ou lentidão no CRM (Salesforce Service Cloud)',
      'Erro ou lentidão no IXC Provedor / Blip / Olos / Zabbix',
      'Bot Caju gerou falsa resolução / abandono ou transbordo sem histórico',
    ],
    'Rede & Equipamentos': [
      'Defeito recorrente ONT Velox VX-200',
      'Queda massiva / rompimento de fibra (Zabbix/NOC)',
      'Saturação de OLT / lentidão regional (Mossoró)',
    ],
  },
  'Cliente': {
    'Equívoco na Pesquisa CSAT': [
      'Cliente confundiu escala da pesquisa (deu nota 1 achando que 0–10 era o máximo ou inverteu 1 como melhor nota)',
      'Cliente avaliou a empresa / produto / preço e não o atendimento do operador',
      'Cliente digitou tecla errada na URA / votou por engano',
    ],
    'Conduta / Comportamento do Cliente': [
      'Cliente mal-educado / agressivo / impaciente durante o atendimento',
      'Cliente desligou antes da conclusão ou recusou realizar testes',
    ],
    'Não Aceitação / Decisão do Titular': [
      'Cliente não aceitou a tratativa / solução conforme processo',
      'Cliente ligou por outro motivo diferente do 1º contato',
      'Cliente não aguardou o prazo informado e rechamou antes',
      'Cliente não soube usar Pix / preferiu boleto ou pagamento em lotérica',
      'Desistência financeira / mudança sem cobertura / concorrência',
    ],
    'Ambiente & Conectividade do Cliente': [
      'Defeito em aparelho particular (TV / celular / roteador próprio)',
      'Sinal de telefonia/celular ruim do lado do cliente (picotes/mudo)',
      'Cabo desconectado ou energia local instável',
      'Sem disponibilidade para testar no momento',
      'Terceiro sem CPF ou sem código OTP de validação',
    ],
  },
};

const FRAUD_TAXONOMY = {
  'Concessão de Vantagem Indevida (KB-FRD-01)': {
    'Religue de Confiança Fora da Regra (KB-022)': [
      'Liberou religue de confiança com >1 fatura ou >30 dias (ex.: 6 meses atrasado sem renegociação KB-023)',
      'Liberou religue de confiança mais de 1x na mesma fatura/mês',
      'Bypass manual de suspensão usando motivo falso (bloqueio indevido)',
    ],
    'Benefício / Desconto Sem Direito em KB': [
      'Concedeu isenção de multa/fidelidade fora da regra',
      'Aplicou desconto ou condição fora da tabela oficial (kbCajuiPlanos)',
      'Liberou upgrade de velocidade ou Chip Cajuí Móvel bonificado sem alçada',
    ],
  },
  'Ajuste / Crédito / Estorno Indevido (KB-FRD-02)': {
    'Crédito Fantasma & Reason-Code Falso': [
      'Lançou crédito/estorno no IXC sem comprovação de falha',
      'Usou falso motivo de queda massiva (divergente do Zabbix/NOC)',
      'Loop de créditos repetidos na mesma conta em janela de 30 dias',
    ],
    'Quebra de Alçada (SoD) & Autoajuste': [
      'Fracionou ajustes menores para burlar limite de alçada N1 (SoD)',
      'Autoajuste ou colusão em conta própria / familiares / amigos (Friends & Family)',
    ],
  },
  'Quebra de Segurança & Titularidade LGPD/PCI (KB-FRD-05)': {
    'Titularidade & Terceiro Sem CPF': [
      'Liberou religue ou alterou conta para terceiro não titular sem CPF',
      'Confirmação passiva de dados cadastrais (leu dados pedindo só "correto?")',
      'Alterou conta para Agente de IA sem conferir código OTP',
    ],
    'Vazamento & Uso Indevido de Tela (PCI)': [
      'Acesso ocioso a cadastro de cliente sem chamada/chat ativo (Idle Lookup)',
      'Cópia/print/anotação de CPF, cartão ou dados bancários fora do CRM',
    ],
  },
  'Fraude de Fila & Manipulação de KPIs (KB-FRD-03)': {
    'Manipulação de Pesquisa & Chamada': [
      'Indução ou coação de nota 5 na pesquisa CSAT ("tem que dar nota 5")',
      'Falsa ligação muda ou falso trote com cliente ativo na linha',
      'Call drop (desligamento proposital de chamada)',
      'Abandono na linha / silêncio >60 segundos sem retorno (NCG-02)',
      'Aux Abuse no Genesys ou palitagem falsa no Salesforce',
    ],
  },
  'Cramming & Fraude Comercial (KB-FRD-04)': {
    'Venda Sem Aceite & Churn Artificial': [
      'Ativação de plano, upgrade ou Chip Cajuí Móvel sem aceite expresso (NCG-06)',
      'Omissão crítica de limitações no upgrade (KB-032) ou ocultou plano menor (KB-041)',
      'Churn artificial (cancelar e recontratar para gerar comissão)',
    ],
  },
  'Conduta Crítica / Desrespeito Grave (KB-FRD-06)': {
    'Ofensa, Agressividade & Ironia': [
      'Palavrão, xingamento ou agressividade verbal contra o cliente (NCG-12)',
      'Ironia, sarcasmo ou deboche explícito (NCG-11)',
      'Ameaça ou constrangimento ao consumidor',
    ],
  },
  'Sem Indício de Fraude (Conforme)': {
    'Auditoria Íntegra': ['Transação e conduta 100% dentro das políticas e KBs da Cajuí'],
  },
};

const OPERATIONAL_TAXONOMY = {
  'Sem Desvio (Conforme)': { 'Atendimento Conforme': ['Fluxo completo, Jeito Cajuí e regra KB aplicados corretamente'] },
  'Jeito Cajuí & Comunicação': {
    'Abertura, Silêncio & Linguagem': [
      'Abertura tardia (>5s no canal Voz)',
      'Pediu CPF/dados antes de acolher e ser solícito ao motivo do cliente',
      'Uso de jargão técnico sem explicação clara (LOS, PON, OLT, dBm, DNS, pro-rata)',
      'Ritmo lento / silêncio prolongado (30s–60s) ou macros robóticas no digital',
    ],
  },
  'Diagnóstico, Sistemas & KB': {
    'Execução Técnica & Sistemas': [
      'Não consultou histórico 30d / IXC Provedor / Zabbix NOC',
      'Fluxo da Base de Conhecimento incompleto ou prazo incorreto',
      'Palitagem/tabulação incorreta ou ausente no Salesforce',
      'Não validou solução junto ao cliente ou não convidou para CSAT (1 a 5)',
    ],
  },
  'Comercial, Planos & Cajuí Móvel': {
    'Consultoria & Transparência': [
      'Não indicou o menor plano que atende o uso real (kbCajuiPlanos)',
      'Não esclareceu limites de cabo 940M / troca ONT Nexon N1 / fatura proporcional',
      'Omissão crítica sobre o que não melhora no upgrade (KB-032) ou plano menor (KB-041)',
      'Inclusão de plano/chip sem aceite expresso (NCG-06)',
    ],
  },
  'Erro Grave / Regulatório (NCG)': {
    'Violação Crítica': [
      'Abandono >60s (NCG-02) ou Call Drop (NCG-01)',
      'Quebra LGPD / confirmação passiva / terceiro sem CPF (NCG-08)',
      'Barreira ao cancelamento / RGC Anatel / CDC (NCG-09)',
      'Religue/vantagem ou ajuste indevido (NCG-07)',
      'Palavrão, grosseria ou sarcasmo (NCG-11 / NCG-12)',
    ],
  },
  'QA de IA, Agente IA & VOC': {
    'Automação & Canais Críticos': [
      'Bot Caju: falsa resolução / abandono silencioso / transbordo sem histórico',
      'Agente Pessoal de IA: falha na tríade Identidade (OTP) · Autorização · Registro',
      'VOC / Ouvidoria L3: prazo legal vencido, exposição LGPD pública ou falta de Closed-Loop',
    ],
  },
  'Ferramenta, Áudio & Sistemas': {
    'Headset, Ruído & Indisponibilidade': [
      'Erro / defeito no headset do operador (chiado, falha de microfone)',
      'Ligação muda ou com ruídos / picotes / estática impedindo comunicação',
      'Indisponibilidade sistêmica geral ou erro no CRM (Salesforce / IXC / Genesys)',
    ],
  },
  'Cliente (Conduta / Equívoco)': {
    'Lado do Cliente': [
      'Cliente mal-educado / agressivo / impaciente durante o contato',
      'Cliente confundiu escala da pesquisa CSAT (0–10 vs 1–5) ou errou tecla',
      'Cliente encerrou antes dos testes ou não aceitou tratativa dentro da regra',
    ],
  },
};

const EXCEPTIONAL_TAXONOMY = {
  'Encantamento Jeito Cajuí': {
    'Destaque para Hall de Boas Práticas': [
      'Acolhimento genuíno e calor humano exemplar ("Conectado com quem é daqui")',
      'Escuta ativa impecável com personalização real do atendimento',
    ],
  },
  'Reversão de Crise / Cliente Detrator': {
    'Gestão Emocional Exemplar': [
      'Reverteu cliente irritado ou pedido de cancelamento com empatia autêntica',
      'Acolhimento humano memorável em situação sensível (luto, urgência, idoso)',
    ],
  },
  'Didática & Resolução Complexa': {
    'Excelência Técnica & Clareza': [
      'Traduziu problema técnico complexo sem jargão, com didática exemplar',
      'Resolução definitiva de alta complexidade evitando rechamada e OS improdutiva',
    ],
  },
};

function getActiveTaxonomyForScorecard(scId) {
  if (FRAUD_SCORECARDS.includes(scId)) return { mode: 'fraud', map: FRAUD_TAXONOMY, cardTitle: 'Classificação de Erro Grave / Fraude & Submotivo', primaryLabel: 'Tipo de Erro Grave / Fraude', reasonLabel: 'Categoria da Fraude', subLabel: 'Submotivo Específico' };
  if (EXCEPTIONAL_SCORECARDS.includes(scId)) return { mode: 'exceptional', map: EXCEPTIONAL_TAXONOMY, cardTitle: 'Classificação de Atendimento Excepcional (Hall & Calibração)', primaryLabel: 'Categoria de Destaque', reasonLabel: 'Eixo de Excelência', subLabel: 'Motivo do Reconhecimento' };
  if (PILLAR_SCORECARDS.includes(scId)) return { mode: 'pillars', map: CAUSE_TAXONOMY, cardTitle: 'Pilares de Responsabilidade & Causa Raiz (FCR / CSAT / Transferência)', primaryLabel: 'Pilar de Responsabilidade', reasonLabel: 'Motivo Principal', subLabel: 'Submotivo Detalhado' };
  return { mode: 'operational', map: OPERATIONAL_TAXONOMY, cardTitle: 'Classificação da Ocorrência & Submotivos', primaryLabel: 'Categoria da Ocorrência', reasonLabel: 'Motivo Principal', subLabel: 'Submotivo Detalhado' };
}

function populatePrimaryClassificationOptions(presetPrimary = '', presetReason = '', presetSub = '') {
  const scId = state.selectedScorecard?.scorecard_id || 'SC-VOICE';
  const tax = getActiveTaxonomyForScorecard(scId);
  const titleEl = document.getElementById('classificationCardTitle');
  if (titleEl) titleEl.innerHTML = `<svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/></svg>${tax.cardTitle}`;
  const pLbl = document.getElementById('classificationPrimaryLabel');
  if (pLbl) pLbl.textContent = tax.primaryLabel;
  const rLbl = document.getElementById('classificationReasonLabel');
  if (rLbl) rLbl.textContent = tax.reasonLabel;
  const sLbl = document.getElementById('classificationSubreasonLabel');
  if (sLbl) sLbl.textContent = tax.subLabel;

  const selP = document.getElementById('inputPillar');
  if (!selP) return;
  const keys = Object.keys(tax.map);
  const chosen = keys.includes(presetPrimary) ? presetPrimary : (keys.find(k => k.toLowerCase().includes('sem ')) || keys[0]);
  selP.innerHTML = keys.map(k => `<option value="${escapeHtml(k)}" ${k === chosen ? 'selected' : ''}>${escapeHtml(k)}</option>`).join('');
  updateCauseReasonOptions(presetReason, presetSub);
}

const ROLE_LABELS = {
  coordinator: 'Coordenação de Qualidade',
  qa_analyst: 'Qualidade · Analista',
  monitor: 'Monitor de Qualidade',
  supervisor: 'Supervisor de Operações',
  agent: 'Agente / Operador',
};

const I18N = {
  pt: {
    nav_home: 'Início', nav_monitoring: 'Monitoria', nav_new: 'Nova Monitoria', nav_evals_admin: 'Monitorias Realizadas', nav_evals_agent: 'Minhas Monitorias',
    nav_scorecards: 'Fichas de Monitoria', nav_calibration: 'Calibração QA', nav_analytics: 'Analítica', nav_productivity: 'Produtividade',
    nav_mgmt: 'Gestão', nav_users: 'Usuários & Acessos', nav_ai: 'Configurações de IA', nav_ai_cal: 'Calibração da IA', nav_settings: 'Página & Metas',
    nav_audit: 'Log de Auditoria', nav_tutorial: 'Tutorial', nav_profile: 'Meu Perfil',
    btn_new: 'Nova Monitoria', theme_dark: 'Noturno', theme_light: 'Diurno',
  },
  en: {
    nav_home: 'Home', nav_monitoring: 'Audits', nav_new: 'New Audit', nav_evals_admin: 'Completed Audits', nav_evals_agent: 'My Audits',
    nav_scorecards: 'Scorecard Builder', nav_calibration: 'QA Calibration', nav_analytics: 'Analytics', nav_productivity: 'Productivity',
    nav_mgmt: 'Management', nav_users: 'Users & Access', nav_ai: 'AI Settings', nav_ai_cal: 'AI Calibration', nav_settings: 'Page & Goals',
    nav_audit: 'Audit Logs', nav_tutorial: 'Guide', nav_profile: 'My Profile',
    btn_new: 'New Audit', theme_dark: 'Dark', theme_light: 'Light',
  },
  es: {
    nav_home: 'Inicio', nav_monitoring: 'Auditoría', nav_new: 'Nueva Auditoría', nav_evals_admin: 'Auditorías Realizadas', nav_evals_agent: 'Mis Auditorías',
    nav_scorecards: 'Gestión de Fichas', nav_calibration: 'Calibración QA', nav_analytics: 'Analítica', nav_productivity: 'Productividad',
    nav_mgmt: 'Gestión', nav_users: 'Usuarios & Accesos', nav_ai: 'Configuración IA', nav_ai_cal: 'Calibración IA', nav_settings: 'Página & Metas',
    nav_audit: 'Registro de Auditoría', nav_tutorial: 'Tutorial', nav_profile: 'Mi Perfil',
    btn_new: 'Nueva Auditoría', theme_dark: 'Oscuro', theme_light: 'Claro',
  },
};

function t(key) {
  return (I18N[state.lang] && I18N[state.lang][key]) || I18N.pt[key] || key;
}

function getInitials(name) {
  const parts = String(name || 'QA').trim().split(/\s+/).filter(Boolean);
  return parts.length >= 2 ? (parts[0][0] + parts[parts.length - 1][0]).toUpperCase() : (parts[0] || 'QA').slice(0, 2).toUpperCase();
}

function formatHMS(seconds) {
  const s = Math.max(0, Math.round(Number(seconds) || 0));
  const h = Math.floor(s / 3600);
  const m = Math.floor((s % 3600) / 60);
  const rem = s % 60;
  return `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(rem).padStart(2, '0')}`;
}

function applyUiPreferences() {
  document.body.classList.toggle('dark-mode', state.theme === 'dark');
  const mode = state.topbarMode || 'glass_clear';
  state.topbarAutoHide = mode === 'translucent_autohide';
  document.body.classList.toggle('topbar-autohide', mode === 'translucent_autohide');
  document.body.classList.toggle('topbar-solid', mode === 'translucent_fixed');
  const lbl = document.getElementById('themeToggleLabel');
  if (lbl) lbl.textContent = state.theme === 'dark' ? t('theme_light') : t('theme_dark');
  const pinBtn = document.getElementById('topbarAutoHideBtn');
  if (pinBtn) {
    pinBtn.classList.toggle('active-pin', mode !== 'translucent_fixed');
    const modeTips = {
      glass_clear: 'Barra Vidro Translúcido (estilo TranslucentTB) — clique para alternar para Auto-ocultar',
      translucent_autohide: 'Barra Vidro Auto-ocultar ao tirar o mouse — clique para alternar para Translúcida Firme',
      translucent_fixed: 'Barra Translúcida Firme — clique para alternar para Vidro Clear (TranslucentTB)',
    };
    pinBtn.title = modeTips[mode] || modeTips.glass_clear;
  }
  const ls = document.getElementById('langSelect');
  if (ls) ls.value = state.lang;
  const nb = document.getElementById('topNewBtnLabel');
  if (nb) nb.textContent = t('btn_new');
  const sBtn = document.getElementById('soundToggleBtn');
  const sLbl = document.getElementById('soundToggleLabel');
  const sIco = document.getElementById('soundToggleIcon');
  if (sBtn) {
    sBtn.classList.toggle('active-pin', Boolean(state.soundEnabled));
    sBtn.title = state.soundEnabled ? 'Bipes sonoros ligados (clique para silenciar)' : 'Bipes sonoros desligados (clique para ativar)';
  }
  if (sLbl) sLbl.textContent = state.soundEnabled ? 'Som' : 'Mudo';
  if (sIco) {
    sIco.innerHTML = state.soundEnabled
      ? '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><path d="M19.07 4.93a10 10 0 0 1 0 14.14"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07"/>'
      : '<polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"/><line x1="23" y1="9" x2="17" y2="15"/><line x1="17" y1="9" x2="23" y2="15"/>';
  }
  document.documentElement.style.fontSize = `${Math.max(88, Math.min(116, state.fontScale || 100))}%`;
}

function playNotificationBeep(kind = 'upload_done') {
  if (!state.soundEnabled) return;
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    const now = ctx.currentTime;
    const seq = kind === 'eval_submitted'
      ? [{ f: 523.25, t: 0, d: 0.11 }, { f: 659.25, t: 0.11, d: 0.11 }, { f: 783.99, t: 0.22, d: 0.18 }]
      : (kind === 'error'
        ? [{ f: 311.13, t: 0, d: 0.14 }, { f: 233.08, t: 0.16, d: 0.2 }]
        : [{ f: 587.33, t: 0, d: 0.11 }, { f: 880.0, t: 0.12, d: 0.16 }]);
    seq.forEach(n => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = kind === 'error' ? 'triangle' : 'sine';
      osc.frequency.setValueAtTime(n.f, now + n.t);
      gain.gain.setValueAtTime(0.001, now + n.t);
      gain.gain.exponentialRampToValueAtTime(0.14, now + n.t + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, now + n.t + n.d);
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.start(now + n.t);
      osc.stop(now + n.t + n.d + 0.02);
    });
    setTimeout(() => { ctx.close?.().catch?.(() => {}); }, 700);
  } catch (e) {}
}

function toggleSoundAlerts() {
  state.soundEnabled = !state.soundEnabled;
  localStorage.setItem('cajui_qa_sound', state.soundEnabled ? '1' : '0');
  applyUiPreferences();
  if (state.soundEnabled) playNotificationBeep('upload_done');
  showToast(state.soundEnabled ? 'Alertas sonoros ativados (bipe ao carregar áudio e enviar monitoria).' : 'Alertas sonoros silenciados.');
}

function setMediaLoadingState(isLoading, filename = '', isError = false, errorMsg = '') {
  const dz = document.getElementById('mediaDropzone');
  const idle = document.getElementById('dropzoneIdleContent');
  const load = document.getElementById('dropzoneLoadingContent');
  if (state.uploadTimer) { clearInterval(state.uploadTimer); state.uploadTimer = null; }
  if (!dz) return;
  dz.classList.toggle('is-loading', Boolean(isLoading));
  dz.classList.toggle('is-error', Boolean(isError));
  idle?.classList.toggle('hidden', Boolean(isLoading));
  load?.classList.toggle('hidden', !isLoading);

  if (isLoading) {
    const isAudio = /\.(wav|mp3|m4a|ogg|webm)$/i.test(filename || '');
    const titleEl = document.getElementById('uploadLoadingTitle');
    const subEl = document.getElementById('uploadLoadingSubtitle');
    if (titleEl) titleEl.textContent = isAudio ? `Transcrevendo áudio "${filename}"...` : `Importando conversa "${filename}"...`;
    let sec = 0;
    if (subEl) subEl.textContent = isAudio ? 'Enviando para transcrição (STT) · 00:00' : 'Lendo arquivo · 00:00';
    state.uploadTimer = setInterval(() => {
      sec += 1;
      if (subEl) {
        const phase = !isAudio ? 'Lendo conversa' : (sec < 3 ? 'Enviando arquivo de áudio' : 'IA transcrevendo falas e minutagem');
        subEl.textContent = `${phase} · ${formatDuration(sec)}`;
      }
    }, 1000);
    // Also show global busy overlay if uploading from Step 3 or Step 4 (replace audio)
    if (state.currentWizardStep >= 3) {
      setGlobalBusyOverlay(true, isAudio ? `Transcrevendo áudio "${filename}"...` : `Importando "${filename}"...`, 'Aguarde — você ouvirá um bipe assim que finalizar');
    }
  } else {
    setGlobalBusyOverlay(false);
    if (isError) {
      document.getElementById('dropzoneTitle').textContent = `Falha ao carregar "${filename || 'arquivo'}"`;
      document.getElementById('dropzoneSubtitle').textContent = errorMsg || 'Verifique o formato ou a conexão da IA e tente novamente.';
    }
  }
}

function setGlobalBusyOverlay(show, title = 'Processando com IA...', baseSub = 'Aguarde alguns instantes') {
  const ov = document.getElementById('aiBusyOverlay');
  if (state.busyTimer) { clearInterval(state.busyTimer); state.busyTimer = null; }
  if (!ov) return;
  ov.classList.toggle('hidden', !show);
  if (show) {
    document.getElementById('aiBusyTitle').textContent = title;
    const sub = document.getElementById('aiBusySubtitle');
    let sec = 0;
    sub.textContent = `${baseSub} · 00:00`;
    state.busyTimer = setInterval(() => {
      sec += 1;
      sub.textContent = `${baseSub} · ${formatDuration(sec)}`;
    }, 1000);
  }
}

function toggleTopbarAutoHide() {
  const order = ['glass_clear', 'translucent_autohide', 'translucent_fixed'];
  const idx = order.indexOf(state.topbarMode || 'glass_clear');
  state.topbarMode = order[(idx + 1) % order.length];
  state.topbarAutoHide = state.topbarMode === 'translucent_autohide';
  localStorage.setItem('cajui_qa_topbar_mode', state.topbarMode);
  applyUiPreferences();
  const msgs = {
    glass_clear: 'Barra em modo Vidro Translúcido Clear (estilo TranslucentTB).',
    translucent_autohide: 'Barra Vidro em modo Auto-ocultar (passe o mouse no topo para revelar).',
    translucent_fixed: 'Barra em modo Translúcida Firme fixada no topo.',
  };
  showToast(msgs[state.topbarMode]);
}

function updateNavProfileBadge() {
  if (!state.user) return;
  const disp = state.user.display_name || state.user.full_name;
  const nameEl = document.getElementById('navUserName');
  const roleEl = document.getElementById('navUserRole');
  const avEl = document.getElementById('navAvatarCircle');
  if (nameEl) nameEl.textContent = disp;
  if (roleEl) roleEl.textContent = ROLE_LABELS[state.user.role] || state.user.role;
  if (avEl) {
    avEl.innerHTML = state.user.avatar_url
      ? `<img src="${escapeHtml(state.user.avatar_url)}" alt="${escapeHtml(disp)}">`
      : escapeHtml(getInitials(disp));
  }
}

function startSessionHeartbeat() {
  stopSessionHeartbeat();
  if (!state.token) return;
  // Immediate lightweight ping + every 30 seconds while logged in
  apiRequest('/api/session/heartbeat', { method: 'POST', body: JSON.stringify({ seconds: 10 }) }).catch(() => {});
  state.heartbeatTimer = setInterval(() => {
    if (state.token && document.visibilityState !== 'hidden') {
      apiRequest('/api/session/heartbeat', { method: 'POST', body: JSON.stringify({ seconds: 30 }) }).catch(() => {});
    }
  }, 30000);
}

function stopSessionHeartbeat() {
  if (state.heartbeatTimer) { clearInterval(state.heartbeatTimer); state.heartbeatTimer = null; }
}

function toggleTheme() {
  state.theme = state.theme === 'dark' ? 'light' : 'dark';
  localStorage.setItem('cajui_qa_theme', state.theme);
  applyUiPreferences();
}

function setPortalLang(lang) {
  state.lang = I18N[lang] ? lang : 'pt';
  localStorage.setItem('cajui_qa_lang', state.lang);
  applyUiPreferences();
  if (state.user) renderSidebar();
  showToast(state.lang === 'en' ? 'Interface language switched to English.' : (state.lang === 'es' ? 'Idioma cambiado a Español.' : 'Idioma alterado para Português (BR).'));
}

function adjustFontSize(delta) {
  state.fontScale = Math.max(88, Math.min(116, (state.fontScale || 100) + delta * 6));
  localStorage.setItem('cajui_qa_font', String(state.fontScale));
  applyUiPreferences();
}

function toggleFullscreen() {
  if (!document.fullscreenElement) document.documentElement.requestFullscreen?.().catch(() => {});
  else document.exitFullscreen?.().catch(() => {});
}

function getChannelIconSvg(channel) {
  const c = String(channel || '').toLowerCase();
  if (c.includes('whatsapp')) {
    return '<svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/><path d="M9.5 9.5c.3 1.8 2.2 3.7 4 4l1.2-1.2 1.8.8v1.4c0 .6-.5 1-1.1 1-3.8-.2-6.7-3.1-6.9-6.9 0-.6.4-1.1 1-1.1h1.4l.8 1.8-1.2 1.2z"/></svg>';
  }
  if (c.includes('voz') || c.includes('telefone')) {
    return '<svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.127.96.361 1.903.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0 1 22 16.92z"/></svg>';
  }
  if (c.includes('bot')) {
    return '<svg class="icon icon-sm" viewBox="0 0 24 24"><rect x="3" y="8" width="18" height="12" rx="3"/><line x1="12" y1="8" x2="12" y2="4"/><circle cx="12" cy="3" r="1"/><circle cx="9" cy="14" r="1"/><circle cx="15" cy="14" r="1"/></svg>';
  }
  if (c.includes('tela')) {
    return '<svg class="icon icon-sm" viewBox="0 0 24 24"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>';
  }
  if (c.includes('público') || c.includes('órgãos') || c.includes('reclame') || c.includes('anatel')) {
    return '<svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M3 11l18-5v12L3 13v-2z"/><path d="M11.6 16.8a3 3 0 1 1-5.8-1.6"/></svg>';
  }
  if (c.includes('e-mail') || c.includes('email')) {
    return '<svg class="icon icon-sm" viewBox="0 0 24 24"><rect x="2" y="4" width="20" height="16" rx="2"/><polyline points="22,6 12,13 2,6"/></svg>';
  }
  return '<svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>';
}

function selectMatchingOption(selectId, rawValue) {
  const sel = document.getElementById(selectId);
  if (!sel || !rawValue) return;
  const target = String(rawValue).trim().toLowerCase();
  const alias = target === 'app' ? 'chat (site e app)' : target;
  for (const opt of sel.options) {
    if (opt.value.toLowerCase() === alias || opt.text.toLowerCase() === alias) {
      sel.value = opt.value;
      return;
    }
  }
  for (const opt of sel.options) {
    if (opt.value.toLowerCase().includes(alias) || alias.includes(opt.value.toLowerCase())) {
      sel.value = opt.value;
      return;
    }
  }
}

function escapeHtml(value) {
  return String(value ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
}

function formatDuration(seconds) {
  const s = Math.max(0, Math.round(Number(seconds) || 0));
  return `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
}

function showToast(message) {
  const el = document.getElementById('toastBanner');
  el.textContent = message;
  el.style.display = 'block';
  setTimeout(() => { el.style.display = 'none'; }, 3600);
}

function hasPermission(perm) {
  return Boolean(state.user && Array.isArray(state.user.permissions) && state.user.permissions.includes(perm));
}

async function apiRequest(url, options = {}) {
  const headers = Object.assign({ 'Content-Type': 'application/json' }, options.headers || {});
  if (state.token) headers['X-Session-Token'] = state.token;
  const response = await fetch(url, Object.assign({}, options, { headers }));
  const contentType = response.headers.get('content-type') || '';
  const data = contentType.includes('application/json') ? await response.json() : await response.text();
  if (!response.ok) throw new Error(data.error || 'Erro na comunicação com o servidor');
  return data;
}

/* ==================== AUTH & SMART LOGIN ==================== */
function refreshCaptcha() {
  const alphabet = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
  let code = '';
  for (let i = 0; i < 4; i++) code += alphabet[Math.floor(Math.random() * alphabet.length)];
  state.captchaCode = code;
  document.getElementById('captchaDisplay').textContent = code;
}

function selectPortalMode(mode) {
  state.portalMode = mode;
  document.getElementById('optAdmin').classList.toggle('active', mode === 'admin');
  document.getElementById('optAgent').classList.toggle('active', mode === 'agent');
  document.getElementById('loginIdentifier').placeholder = mode === 'agent'
    ? 'matrícula ou nome.sobrenome@cajuifibra.com.br'
    : 'nome.sobrenome@cajuifibra.com.br';
}

async function handleLogin(event) {
  event.preventDefault();
  const errorBox = document.getElementById('loginError');
  errorBox.classList.add('hidden');

  const enteredCaptcha = document.getElementById('loginCaptcha').value.replace(/\s+/g, '').toUpperCase();
  if (enteredCaptcha !== state.captchaCode) {
    errorBox.textContent = 'Código de verificação incorreto. Tente novamente.';
    errorBox.classList.remove('hidden');
    applyUiPreferences();
refreshCaptcha();
    document.getElementById('loginCaptcha').value = '';
    return;
  }

  try {
    const res = await apiRequest('/api/auth/login', {
      method: 'POST',
      body: JSON.stringify({
        identifier: document.getElementById('loginIdentifier').value,
        password: document.getElementById('loginPassword').value,
        portal_type: state.portalMode,
      }),
    });
    state.token = res.token;
    state.user = res.user;
    sessionStorage.setItem('cajui_qa_token', state.token);
    await bootstrapAuthenticatedApp();
  } catch (err) {
    errorBox.textContent = err.message;
    errorBox.classList.remove('hidden');
    applyUiPreferences();
refreshCaptcha();
  }
}

async function handleLogout() {
  stopStopwatch();
  stopSessionHeartbeat();
  try { await apiRequest('/api/auth/logout', { method: 'POST' }); } catch (e) {}
  state.token = '';
  state.user = null;
  sessionStorage.removeItem('cajui_qa_token');
  document.getElementById('appView').classList.add('hidden');
  document.getElementById('loginView').classList.remove('hidden');
  document.getElementById('loginCaptcha').value = '';
  applyUiPreferences();
  refreshCaptcha();
}

async function bootstrapAuthenticatedApp() {
  document.getElementById('loginView').classList.add('hidden');
  document.getElementById('appView').classList.remove('hidden');
  updateNavProfileBadge();

  document.getElementById('topNewBtn').classList.toggle('hidden', !hasPermission('create_evaluation'));
  document.getElementById('navSettingsGearBtn')?.classList.toggle('hidden', !hasPermission('manage_users'));

  try {
    const stRes = await apiRequest('/api/settings');
    if (stRes.settings) {
      state.settings = Object.assign(state.settings, stRes.settings);
      if (localStorage.getItem('cajui_qa_topbar_autohide') === null) {
        state.topbarAutoHide = state.settings.topbar_mode === 'translucent_autohide';
      }
    }
  } catch (e) {}
  applyUiPreferences();
  startSessionHeartbeat();

  const scRes = await apiRequest('/api/scorecards');
  state.scorecards = scRes.scorecards || [];
  if (hasPermission('create_evaluation')) {
    const agRes = await apiRequest('/api/agents');
    state.agents = agRes.agents || [];
    populateAgentDatalist();
    try { state.aiStatus = await apiRequest('/api/ai/status'); } catch (e) {}
    try { const calRes = await apiRequest('/api/ai/calibrations'); state.pendingCalibrations = calRes.pending_count || 0; } catch (e) {}
  }
  await fetchEvaluations();
  renderTopNavbar();
  navigateTo('home');
}

async function fetchEvaluations() {
  const res = await apiRequest('/api/evaluations');
  state.evaluations = res.evaluations || [];
}

function renderTopNavbar() {
  if (!state.user) return;
  const isAgent = state.user.role === 'agent';
  const openDisputes = state.evaluations.filter(e => e.workflow_status === 'Em contestação').length;
  const pendingAck = state.evaluations.filter(e => e.workflow_status === 'Aguardando ciência do agente').length;
  const badgeVal = isAgent ? pendingAck : openDisputes;

  let html = `
    <div class="top-nav-item">
      <button type="button" class="top-nav-link" id="nav-home" data-tip="${t('nav_home')}" title="${t('nav_home')}" onclick="navigateTo('home')">
        <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>
        <span class="nav-label">${t('nav_home')}</span>
      </button>
    </div>`;

  if (isAgent) {
    html += `
      <div class="top-nav-item">
        <button type="button" class="top-nav-link" id="nav-evaluations" data-tip="${t('nav_evals_agent')}" title="${t('nav_evals_agent')}" onclick="navigateTo('evaluations')">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
          <span class="nav-label">${t('nav_evals_agent')}</span>
          ${badgeVal ? `<span class="nav-badge">${badgeVal}</span>` : ''}
        </button>
      </div>`;
  } else {
    html += `
      <div class="top-nav-item">
        <button type="button" class="top-nav-link" id="nav-group-monitoring" data-tip="${t('nav_monitoring')}" title="${t('nav_monitoring')}" onclick="navigateTo('evaluations')">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
          <span class="nav-label">${t('nav_monitoring')}</span><span class="nav-caret">▾</span>
          ${badgeVal ? `<span class="nav-badge">${badgeVal}</span>` : ''}
        </button>
        <div class="nav-dropdown">
          ${hasPermission('create_evaluation') ? `<button type="button" class="nav-drop-btn" id="nav-new-evaluation" onclick="navigateTo('new-evaluation')"><svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="16"/><line x1="8" y1="12" x2="16" y2="12"/></svg>${t('nav_new')}</button>` : ''}
          <button type="button" class="nav-drop-btn" id="nav-evaluations" onclick="navigateTo('evaluations')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/></svg>${t('nav_evals_admin')}${badgeVal ? `<span class="nav-badge" style="margin-left:auto">${badgeVal}</span>` : ''}</button>
          <button type="button" class="nav-drop-btn" id="nav-ai-qa-drop" onclick="navigateTo('ai-qa')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10.7l-5.2 2.4L12 19l-2.8-5.9L4 10.7l6.1-1.9Z"/></svg>Monitoria por IA (1.200 + 60 WAVs)</button>
          <button type="button" class="nav-drop-btn" id="nav-calibration-drop" onclick="navigateTo('calibration')"><svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>${t('nav_calibration')} (COPC &amp; Nota 100)</button>
          ${hasPermission('manage_users') ? `<button type="button" class="nav-drop-btn" id="nav-scorecards" onclick="navigateTo('scorecards')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/></svg>${t('nav_scorecards')}</button>` : ''}
        </div>
      </div>
      <div class="top-nav-item">
        <button type="button" class="top-nav-link" id="nav-ai-qa" data-tip="Monitoria por IA" title="Monitoria por IA · 1.200 Contatos & 60 Áudios .wav" onclick="navigateTo('ai-qa')">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10.7l-5.2 2.4L12 19l-2.8-5.9L4 10.7l6.1-1.9Z"/></svg>
          <span class="nav-label">Monitoria IA</span>
        </button>
      </div>
      <div class="top-nav-item">
        <button type="button" class="top-nav-link" id="nav-calibration" data-tip="${t('nav_calibration')}" title="${t('nav_calibration')}" onclick="navigateTo('calibration')">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>
          <span class="nav-label">${t('nav_calibration')}</span>
        </button>
      </div>
      <div class="top-nav-item">
        <button type="button" class="top-nav-link" id="nav-analytics" data-tip="${t('nav_analytics')}" title="${t('nav_analytics')}" onclick="navigateTo('analytics')">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M21.21 15.89A10 10 0 1 1 8 2.83"/><path d="M22 12A10 10 0 0 0 12 2v10z"/></svg>
          <span class="nav-label">${t('nav_analytics')}</span>
        </button>
      </div>
      <div class="top-nav-item">
        <button type="button" class="top-nav-link" id="nav-productivity" data-tip="${t('nav_productivity')}" title="${t('nav_productivity')}" onclick="navigateTo('productivity')">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
          <span class="nav-label">${t('nav_productivity')}</span>
        </button>
      </div>`;
  }

  if (hasPermission('manage_users') || hasPermission('view_audit_logs')) {
    html += `
      <div class="top-nav-item">
        <button type="button" class="top-nav-link" id="nav-group-mgmt" data-tip="${t('nav_mgmt')}" title="${t('nav_mgmt')}" onclick="navigateTo('users')">
          <svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1-2.83 2.83l-.06-.06a1.65 1.65 0 0 0-1.82-.33"/></svg>
          <span class="nav-label">${t('nav_mgmt')}</span><span class="nav-caret">▾</span>
        </button>
        <div class="nav-dropdown">
          ${hasPermission('manage_users') ? `<button type="button" class="nav-drop-btn" id="nav-users" onclick="navigateTo('users')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/></svg>${t('nav_users')}</button>` : ''}
          ${hasPermission('manage_users') ? `<button type="button" class="nav-drop-btn" id="nav-ai-settings" onclick="navigateTo('ai-settings')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10.7l-5.2 2.4L12 19l-2.8-5.9L4 10.7l6.1-1.9Z"/></svg>${t('nav_ai')}</button>` : ''}
          ${hasPermission('manage_users') ? `<button type="button" class="nav-drop-btn" id="nav-ai-calibration" onclick="navigateTo('ai-calibration')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V3s-1 1-4 1-5-2-8-2-4 1-4 1z"/><line x1="4" y1="22" x2="4" y2="15"/></svg>${t('nav_ai_cal')}${state.pendingCalibrations ? `<span class="nav-badge" style="margin-left:auto">${state.pendingCalibrations}</span>` : ''}</button>` : ''}
          ${hasPermission('manage_users') ? `<button type="button" class="nav-drop-btn" id="nav-settings" onclick="navigateTo('settings')"><svg class="icon icon-sm" viewBox="0 0 24 24"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="3" y1="9" x2="21" y2="9"/></svg>${t('nav_settings')}</button>` : ''}
          ${hasPermission('view_audit_logs') ? `<button type="button" class="nav-drop-btn" id="nav-audit-logs" onclick="navigateTo('audit-logs')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>${t('nav_audit')}</button>` : ''}
        </div>
      </div>`;
  }

  html += `
    <div class="top-nav-item">
      <button type="button" class="top-nav-link" id="nav-tutorial" data-tip="${t('nav_tutorial')}" title="${t('nav_tutorial')}" onclick="navigateTo('tutorial')">
        <svg class="icon icon-sm" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>
        <span class="nav-label">${t('nav_tutorial')}</span>
      </button>
    </div>`;

  const menu = document.getElementById('topNavMenu');
  if (menu) menu.innerHTML = html;
  updateNavProfileBadge();
  applyUiPreferences();
}

function renderSidebar() { renderTopNavbar(); }

async function navigateTo(viewId) {
  document.querySelectorAll('.top-nav-link, .nav-drop-btn').forEach(b => b.classList.remove('active'));
  const btn = document.getElementById(`nav-${viewId}`);
  if (btn) btn.classList.add('active');
  if (['new-evaluation', 'evaluations', 'scorecards'].includes(viewId)) {
    document.getElementById('nav-group-monitoring')?.classList.add('active');
  }
  if (['users', 'ai-settings', 'ai-calibration', 'settings', 'audit-logs'].includes(viewId)) {
    document.getElementById('nav-group-mgmt')?.classList.add('active');
  }

  ['home', 'new-evaluation', 'evaluations', 'ai-qa', 'scorecards', 'calibration', 'analytics', 'productivity', 'profile', 'settings', 'users', 'ai-settings', 'ai-calibration', 'audit-logs', 'tutorial'].forEach(id => {
    document.getElementById(`view-${id}`)?.classList.toggle('hidden', id !== viewId);
  });

  if (viewId !== 'new-evaluation') stopStopwatch();

  const titles = {
    home: 'Início',
    'new-evaluation': state.editingId ? `Editando ${state.editingId}` : 'Nova Monitoria',
    evaluations: state.user.role === 'agent' ? 'Minhas Monitorias' : 'Monitorias Realizadas',
    'ai-qa': 'Monitoria por IA · 1.200 Contatos & Biblioteca de Áudios .wav',
    scorecards: 'Construtor & Gestão de Fichas (QA)',
    calibration: 'Calibração QA · Benchmark COPC, Match & Contra-Monitoria Nota 100',
    analytics: 'Analítica Operacional & Diagnóstico (BI Interativo)',
    productivity: 'Produtividade & Tempo Logado',
    profile: 'Meu Perfil & Preferências',
    settings: 'Configurações de Página & Metas',
    users: 'Gestão de Usuários & Permissões',
    'ai-settings': 'Configurações de IA Híbrida (STT + LLM + RAG)',
    'ai-calibration': 'Calibração da IA · Aprovação de Sugestões & Regras',
    'audit-logs': 'Log de Auditoria (Coordenação)',
    tutorial: 'Tutorial Interativo · Cajuí QA',
  };
  document.getElementById('pageTitle').textContent = titles[viewId] || 'Cajuí QA';

  if (viewId === 'home') { await fetchEvaluations(); renderHomeView(); }
  if (viewId === 'new-evaluation' && !state.editingId) {
    if (!tryRestoreDraft()) resetNewEvaluationWizard();
  }
  if (viewId === 'evaluations') { state.evalPage = 1; await fetchEvaluations(); renderEvaluationsView(); }
  if (viewId === 'ai-qa') await renderAiQaView();
  if (viewId === 'scorecards') await renderScorecardsManagerView();
  if (viewId === 'calibration') await renderCalibrationView();
  if (viewId === 'analytics') await renderAnalyticsView();
  if (viewId === 'productivity') await renderProductivityView();
  if (viewId === 'profile') renderProfileView();
  if (viewId === 'settings') await renderSettingsView();
  if (viewId === 'users') await renderUsersView();
  if (viewId === 'ai-settings') await renderAiSettingsView();
  if (viewId === 'ai-calibration') await renderAiCalibrationView();
  if (viewId === 'audit-logs') await renderAuditLogsView();
  if (viewId === 'tutorial') renderTutorialView();
}

/* ==================== HOME VIEW ==================== */
function renderHomeView() {
  const isAgent = state.user.role === 'agent';
  const total = state.evaluations.length;
  const pending = state.evaluations.filter(e => e.workflow_status === 'Aguardando ciência do agente').length;
  const disputed = state.evaluations.filter(e => e.workflow_status === 'Em contestação').length;
  const avg = total ? (state.evaluations.reduce((acc, e) => acc + Number(e.final_score || 0), 0) / total).toFixed(1).replace('.', ',') : '—';

  document.getElementById('view-home').innerHTML = `
    <div class="card" style="background:linear-gradient(120deg,#162221 0%,#233B39 100%);color:#fff;border:0">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:14px">
        <div>
          <span style="font-size:11px;text-transform:uppercase;letter-spacing:.12em;color:var(--brand-primary);font-weight:700">${ROLE_LABELS[state.user.role]}</span>
          <h2 style="font-family:'Archivo Black',sans-serif;font-size:22px;margin:6px 0;color:#fff">Olá, ${escapeHtml((state.user.display_name || state.user.full_name).split(' ')[0])}!</h2>
          <p style="font-size:13px;color:#C8DDD9;max-width:600px">${
            isAgent
              ? 'Consulte suas avaliações abertas no portal, baixe em PDF, solicite contestação em itens específicos se discordar e valide sua ciência com a senha única.'
              : 'Ambiente dedicado exclusivamente às monitorias humanas. Escolha uma ficha, anexe a gravação (.wav) ou conversa de chat (.txt/.json) e acompanhe a produtividade.'
          }</p>
        </div>
        <div style="display:flex;gap:10px;flex-wrap:wrap">
          ${hasPermission('create_evaluation') ? `<button class="btn" style="background:var(--brand-primary);color:#13201F" onclick="navigateTo('new-evaluation')"><svg class="icon icon-sm" viewBox="0 0 24 24"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>Nova Monitoria</button>` : ''}
          <button class="btn btn-ghost" style="color:#fff;border-color:rgba(255,255,255,.28)" onclick="navigateTo('tutorial')">Ver Tutorial</button>
        </div>
      </div>
    </div>

    <div class="stats-grid">
      <div class="stat-card"><div><small>${isAgent ? 'Minhas Avaliações' : 'Monitorias no Escopo'}</small><b>${total}</b><span>Registradas no portal</span></div><div class="stat-icon"><svg class="icon" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg></div></div>
      <div class="stat-card"><div><small>Nota Média</small><b>${avg}</b><span>Escala 0 a 100</span></div><div class="stat-icon"><svg class="icon" viewBox="0 0 24 24"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg></div></div>
      <div class="stat-card"><div><small>Aguardando Ciência</small><b>${pending}</b><span>Pendente senha única</span></div><div class="stat-icon" style="background:var(--warning-bg);color:var(--warning)"><svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><line x1="12" y1="8" x2="12" y2="12"/><line x1="12" y1="16" x2="12.01" y2="16"/></svg></div></div>
      <div class="stat-card"><div><small>Em Contestação</small><b>${disputed}</b><span>Aguardando Qualidade</span></div><div class="stat-icon" style="background:var(--danger-bg);color:var(--danger)"><svg class="icon" viewBox="0 0 24 24"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg></div></div>
    </div>

    <div class="card">
      <div class="card-header">
        <h2>Últimas Monitorias Registradas</h2>
        <button class="btn btn-secondary btn-sm" onclick="navigateTo('evaluations')">Ver todas</button>
      </div>
      ${total === 0
        ? `<div style="text-align:center;padding:34px 16px;color:var(--text-muted)">
            <svg class="icon icon-lg" style="color:var(--brand-primary);margin-bottom:8px" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
            <p style="font-weight:600;color:var(--sidebar-bg)">Nenhuma monitoria registrada ainda.</p>
            <p style="font-size:12.5px;margin-top:4px">${isAgent ? 'Quando uma monitoria sua for finalizada, ela aparecerá aqui.' : 'Clique em "Nova Monitoria", escolha a ficha e anexe uma gravação (.wav) ou conversa de chat (.txt/.json).'}</p>
          </div>`
        : buildEvaluationsTableHtml(state.evaluations.slice(0, 6))}
    </div>`;
}

/* ==================== NEW EVALUATION WIZARD ==================== */
function populateAgentDatalist() {
  const dl = document.getElementById('agentDatalist');
  if (!dl) return;
  dl.innerHTML = state.agents.map(a => `<option value="${escapeHtml(a.employee_id)} · ${escapeHtml(a.full_name)} (${escapeHtml(a.corporate_email)})"></option>`).join('');
}

function fillAgentFields(agent) {
  if (!agent) return;
  document.getElementById('inputEmployeeId').value = agent.employee_id;
  document.getElementById('inputAgentName').value = agent.full_name;
  document.getElementById('inputAgentEmail').value = agent.corporate_email || '';
  document.getElementById('inputSupervisor').value = agent.supervisor_name || '';
  const pbi = agent.powerbi_profile || null;
  state.currentAgentPbi = pbi;
  document.getElementById('inputShiftSkill').value = pbi
    ? `${agent.shift || '—'} (${agent.shift_start || '07:00'}–${agent.shift_end || '23:00'}) · ${pbi.canal_exclusivo || agent.channel_focus || '—'} · ${pbi.site_operacao || ''}`
    : `${agent.shift || '—'} (${agent.shift_start || '07:00'}–${agent.shift_end || '23:00'}) · ${agent.channel_focus || '—'}`;
  state.selectedAgentShift = {
    shift: agent.shift || '',
    start: agent.shift_start || '07:00',
    end: agent.shift_end || '23:00',
    breaks: pbi ? [
      { label: 'Pausa 1 (10 min)', range: pbi.pausa_1_10min },
      { label: 'Pausa Lanche (20 min)', range: pbi.pausa_lanche_20min },
      { label: 'Pausa 2 (10 min)', range: pbi.pausa_2_10min },
    ] : [],
  };
  const hint = document.getElementById('shiftWindowHint');
  if (hint) hint.textContent = pbi
    ? `(Turno ${agent.shift || '—'}: ${state.selectedAgentShift.start}–${state.selectedAgentShift.end} · Pausas NR-17: ${pbi.pausa_1_10min} / ${pbi.pausa_lanche_20min} / ${pbi.pausa_2_10min})`
    : `(Turno ${agent.shift || '—'}: ${state.selectedAgentShift.start}–${state.selectedAgentShift.end})`;
  // If time was NOT imported from a contact file, auto-suggest a realistic time inside the operator's real shift!
  if (!state.contactTimeImported) {
    const sh = (agent.shift || '').toLowerCase();
    const suggested = sh.includes('manh') ? '09:35' : (sh.includes('tarde') ? '15:20' : (sh.includes('noit') ? '19:40' : '10:30'));
    const tEl = document.getElementById('inputContactTime');
    if (tEl) tEl.value = suggested;
  }
  checkShiftTimeConsistency();
  state.currentAgentKpis = agent.kpis && Object.keys(agent.kpis).length
    ? Object.assign({}, agent.kpis)
    : { employee_id: agent.employee_id, period_label: 'Nov/2026', qa_score: 88.5, csat: 3.65, recontact_24h_pct: 4.5, repeat_7d_pct: 21.5, tma_sec: 516, tph: 3.56, l2_escalation_pct: 6.8, fcr_quartile: 'Q2', monthly_audits: 3, correlation_note: 'Média operacional da central (editável)' };
  state.editingKpisInline = false;
  if (document.getElementById('fcrQuartile') && state.currentAgentKpis.fcr_quartile) {
    document.getElementById('fcrQuartile').value = state.currentAgentKpis.fcr_quartile;
  }
  renderAgentKpiStrips();
}

function timeToMin(hhmm) {
  const m = String(hhmm || '').match(/^(\d{1,2}):(\d{2})/);
  return m ? parseInt(m[1], 10) * 60 + parseInt(m[2], 10) : -1;
}

function checkShiftTimeConsistency() {
  const warnEl = document.getElementById('shiftTimeWarning');
  if (!warnEl) return;
  const sw = state.selectedAgentShift;
  const cur = document.getElementById('inputContactTime')?.value || '';
  if (!sw || !cur || !sw.start || !sw.end) { warnEl.classList.add('hidden'); return; }
  const cMin = timeToMin(cur), sMin = timeToMin(sw.start), eMin = timeToMin(sw.end);
  if (cMin >= 0 && sMin >= 0 && eMin >= 0 && (cMin < sMin || cMin > eMin)) {
    warnEl.textContent = `Atenção: ${cur} está fora do turno oficial deste operador (${sw.shift} · ${sw.start} às ${sw.end}). Confirme se foi hora extra/troca de escala ou ajuste o horário.`;
    warnEl.classList.remove('hidden');
    return;
  }
  const hitBreak = (sw.breaks || []).find(b => {
    const parts = String(b.range || '').replace('-', '–').split('–');
    if (parts.length !== 2) return false;
    const b1 = timeToMin(parts[0]), b2 = timeToMin(parts[1]);
    return b1 >= 0 && b2 >= 0 && cMin >= b1 && cMin < b2;
  });
  if (hitBreak) {
    warnEl.textContent = `Atenção NR-17: ${cur} coincide com a ${hitBreak.label} do operador (${hitBreak.range}). Verifique o horário real do contato.`;
    warnEl.classList.remove('hidden');
  } else {
    warnEl.classList.add('hidden');
  }
}

function kpiStatusClass(metric, val) {
  const n = Number(val);
  if (metric === 'qa') return n >= 90 ? 'ok' : (n >= 82 ? 'warn' : 'bad');
  if (metric === 'csat') return n >= 4.0 ? 'ok' : (n >= 3.5 ? 'warn' : 'bad');
  if (metric === 'rec24') return n <= 4.0 ? 'ok' : (n <= 5.5 ? 'warn' : 'bad');
  if (metric === 'rep7') return n <= 15.0 ? 'ok' : (n <= 22.0 ? 'warn' : 'bad');
  if (metric === 'tma') return n <= 540 ? 'ok' : (n <= 600 ? 'warn' : 'bad');
  if (metric === 'tph') return n >= 4.0 ? 'ok' : (n >= 3.4 ? 'warn' : 'bad');
  if (metric === 'l2') return n <= 7.0 ? 'ok' : (n <= 9.0 ? 'warn' : 'bad');
  return 'ok';
}

function renderAgentKpiStrips() {
  const k = state.currentAgentKpis;
  const targets = ['agentKpisStripStep2', 'agentKpisStripStep3'];
  if (!k) {
    targets.forEach(id => document.getElementById(id)?.classList.add('hidden'));
    return;
  }
  const html = state.editingKpisInline
    ? `<div class="kpi-strip">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
          <strong style="font-size:12.5px;color:var(--sidebar-bg)">Corrigir KPIs do Operador (${escapeHtml(k.employee_id || '')} · ${escapeHtml(k.period_label || 'Nov/2026')})</strong>
          <div style="display:flex;gap:6px">
            <button type="button" class="btn btn-sm" onclick="saveAgentKpisInline(true)">Salvar na Base &amp; Ficha</button>
            <button type="button" class="btn btn-secondary btn-sm" onclick="saveAgentKpisInline(false)">Aplicar só nesta Ficha</button>
            <button type="button" class="btn btn-ghost btn-sm" onclick="state.editingKpisInline=false;renderAgentKpiStrips()">Cancelar</button>
          </div>
        </div>
        <div class="kpi-strip-grid" style="margin-top:10px">
          <div class="field" style="margin:0"><label>Nota QA (Meta ≥90)</label><input id="kpiEditQa" type="number" step="0.1" value="${escapeHtml(k.qa_score)}"></div>
          <div class="field" style="margin:0"><label>CSAT (Meta ≥4,0)</label><input id="kpiEditCsat" type="number" step="0.05" value="${escapeHtml(k.csat)}"></div>
          <div class="field" style="margin:0"><label>Recontato 24h % (≤4%)</label><input id="kpiEditRec24" type="number" step="0.1" value="${escapeHtml(k.recontact_24h_pct)}"></div>
          <div class="field" style="margin:0"><label>Rechamada 7d % (≤15%)</label><input id="kpiEditRep7" type="number" step="0.1" value="${escapeHtml(k.repeat_7d_pct)}"></div>
          <div class="field" style="margin:0"><label>TMA seg (≤540s)</label><input id="kpiEditTma" type="number" step="1" value="${escapeHtml(k.tma_sec)}"></div>
          <div class="field" style="margin:0"><label>TPH (≥4,0)</label><input id="kpiEditTph" type="number" step="0.05" value="${escapeHtml(k.tph)}"></div>
          <div class="field" style="margin:0"><label>Escalon. L2 % (≤7%)</label><input id="kpiEditL2" type="number" step="0.1" value="${escapeHtml(k.l2_escalation_pct)}"></div>
          <div class="field" style="margin:0"><label>Quartil FCR</label><select id="kpiEditQuart">${['Q1','Q2','Q3','Q4'].map(q=>`<option ${q===k.fcr_quartile?'selected':''}>${q}</option>`).join('')}</select></div>
        </div>
        <div class="field" style="margin:8px 0 0"><label>Leitura de Correlação</label><input id="kpiEditNote" value="${escapeHtml(k.correlation_note || '')}"></div>
      </div>`
    : `<div class="kpi-strip">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
          <div style="font-size:12.5px">
            <strong style="color:var(--sidebar-bg)">KPIs Atuais do Operador · ${escapeHtml(k.period_label || 'Nov/2026')}</strong>
            <span class="badge ${k.fcr_quartile==='Q1'?'badge-success':(k.fcr_quartile==='Q4'?'badge-danger':'badge-warning')}" style="margin-left:6px">Quartil ${escapeHtml(k.fcr_quartile || 'Q2')}</span>
            <small style="color:var(--text-muted);margin-left:6px">${escapeHtml(k.monthly_audits || 0)} monitorias/mês</small>
          </div>
          <button type="button" class="btn btn-ghost btn-sm" onclick="state.editingKpisInline=true;renderAgentKpiStrips()">Corrigir KPIs</button>
        </div>
        <div class="kpi-strip-grid">
          <div class="kpi-pill ${kpiStatusClass('qa', k.qa_score)}"><small>Nota QA (≥90)</small><b>${Number(k.qa_score).toFixed(1)}</b></div>
          <div class="kpi-pill ${kpiStatusClass('csat', k.csat)}"><small>CSAT (≥4,0)</small><b>${Number(k.csat).toFixed(2)}</b></div>
          <div class="kpi-pill ${kpiStatusClass('rec24', k.recontact_24h_pct)}"><small>Recontato 24h (≤4%)</small><b>${Number(k.recontact_24h_pct).toFixed(1)}%</b></div>
          <div class="kpi-pill ${kpiStatusClass('rep7', k.repeat_7d_pct)}"><small>Rechamada 7d (≤15%)</small><b>${Number(k.repeat_7d_pct).toFixed(1)}%</b></div>
          <div class="kpi-pill ${kpiStatusClass('tma', k.tma_sec)}"><small>TMA (≤540s)</small><b>${k.tma_sec}s</b></div>
          <div class="kpi-pill ${kpiStatusClass('tph', k.tph)}"><small>TPH (≥4,0)</small><b>${Number(k.tph).toFixed(2)}</b></div>
          <div class="kpi-pill ${kpiStatusClass('l2', k.l2_escalation_pct)}"><small>Escalon. L2 (≤7%)</small><b>${Number(k.l2_escalation_pct).toFixed(1)}%</b></div>
          <div class="kpi-pill ok"><small>Fonte KPI</small><b style="font-size:11.5px">${escapeHtml((k.updated_by || 'Base Nov/26').slice(0, 22))}</b></div>
        </div>
        ${k.correlation_note ? `<div style="margin-top:8px;font-size:11.5px;color:var(--text-muted)"><b>Correlação operacional:</b> ${escapeHtml(k.correlation_note)}</div>` : ''}
        ${state.currentAgentPbi ? `<div style="margin-top:8px;padding:8px 10px;border-radius:9px;background:var(--brand-tint);border:1px solid rgba(46,140,131,.3);font-size:11.5px;display:flex;flex-wrap:wrap;gap:8px;align-items:center">
          <span class="badge badge-success">🟢 Power BI Ao Vivo</span>
          <span><b>Site:</b> ${escapeHtml(state.currentAgentPbi.site_operacao)} (${escapeHtml(state.currentAgentPbi.regime_trabalho)})</span>
          <span><b>Canal Exclusivo:</b> ${escapeHtml(state.currentAgentPbi.canal_exclusivo)}</span>
          <span><b>Senioridade:</b> ${escapeHtml(state.currentAgentPbi.faixa_senioridade)} (${state.currentAgentPbi.tempo_empresa_meses}m)</span>
          <span><b>Log Médio:</b> ${escapeHtml(state.currentAgentPbi.hora_log_media)}</span>
          <span><b>Pausas NR-17 (40m):</b> ${escapeHtml(state.currentAgentPbi.pausa_1_10min)} · <b>${escapeHtml(state.currentAgentPbi.pausa_lanche_20min)}</b> · ${escapeHtml(state.currentAgentPbi.pausa_2_10min)}</span>
          ${state.currentAgentPbi.latest_week && state.currentAgentPbi.latest_week.label ? `<span><b>Últ. Semana (${escapeHtml(state.currentAgentPbi.latest_week.label)}):</b> QA ${state.currentAgentPbi.latest_week.nota_qa} · CSAT ${state.currentAgentPbi.latest_week.csat} · Rec24h ${state.currentAgentPbi.latest_week.recontato_24h_pct}%</span>` : ''}
        </div>` : ''}
      </div>`;
  targets.forEach(id => {
    const el = document.getElementById(id);
    if (!el) return;
    el.innerHTML = html;
    el.classList.remove('hidden');
  });
}

async function saveAgentKpisInline(persistToDb) {
  const k = Object.assign({}, state.currentAgentKpis || {});
  const stepBox = document.getElementById(state.currentWizardStep === 3 ? 'agentKpisStripStep3' : 'agentKpisStripStep2');
  const q = sel => stepBox ? stepBox.querySelector(sel) : document.querySelector(sel);
  k.qa_score = Number(q('#kpiEditQa')?.value || k.qa_score);
  k.csat = Number(q('#kpiEditCsat')?.value || k.csat);
  k.recontact_24h_pct = Number(q('#kpiEditRec24')?.value || k.recontact_24h_pct);
  k.repeat_7d_pct = Number(q('#kpiEditRep7')?.value || k.repeat_7d_pct);
  k.tma_sec = Math.round(Number(q('#kpiEditTma')?.value || k.tma_sec));
  k.tph = Number(q('#kpiEditTph')?.value || k.tph);
  k.l2_escalation_pct = Number(q('#kpiEditL2')?.value || k.l2_escalation_pct);
  k.fcr_quartile = q('#kpiEditQuart')?.value || k.fcr_quartile;
  k.correlation_note = (q('#kpiEditNote')?.value || '').trim();
  k.updated_by = persistToDb ? `${state.user.full_name} (salvo)` : 'Ajustado nesta ficha';
  state.currentAgentKpis = k;
  state.editingKpisInline = false;
  if (document.getElementById('fcrQuartile')) document.getElementById('fcrQuartile').value = k.fcr_quartile;

  if (persistToDb && k.employee_id) {
    try {
      await apiRequest(`/api/agents/${k.employee_id}/kpis`, { method: 'PUT', body: JSON.stringify(k) });
      const ag = state.agents.find(a => a.employee_id === k.employee_id);
      if (ag) ag.kpis = Object.assign({}, k);
      showToast('KPIs do operador atualizados na base e aplicados na ficha!');
    } catch (err) {
      showToast(`Erro ao salvar KPIs: ${err.message}`);
    }
  } else {
    showToast('KPIs corrigidos e aplicados nesta ficha.');
  }
  renderAgentKpiStrips();
  saveDraft();
}

function handleAgentSearch() {
  const query = (document.getElementById('agentSearchInput').value || '').trim().toLowerCase();
  if (!query) return;
  const hit = state.agents.find(a =>
    query.startsWith(`${a.employee_id.toLowerCase()} `) ||
    a.employee_id.toLowerCase() === query ||
    a.full_name.toLowerCase() === query ||
    (a.corporate_email || '').toLowerCase() === query ||
    `${a.employee_id} · ${a.full_name} (${a.corporate_email})`.toLowerCase() === query
  );
  if (hit) fillAgentFields(hit);
}

function lookupAgentById() {
  const id = (document.getElementById('inputEmployeeId').value || '').trim().toUpperCase();
  const hit = state.agents.find(a => a.employee_id.toUpperCase() === id);
  if (hit) fillAgentFields(hit);
}

function draftStorageKey() {
  return state.user ? `cajui_qa_draft_v1_${state.user.username}` : '';
}

function saveDraft() {
  const key = draftStorageKey();
  if (!key || state.editingId || !state.selectedScorecard) return;
  const draft = {
    saved_at: new Date().toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' }),
    step: state.currentWizardStep,
    scorecard_id: state.selectedScorecard.scorecard_id,
    uploadedMedia: state.uploadedMedia,
    aiAnalysis: state.aiAnalysis,
    copilotHistory: state.copilotHistory,
    aiAssistEnabled: state.aiAssistEnabled,
    itemAnswers: state.itemAnswers,
    stopwatchSec: state.stopwatchSec,
    fields: {
      agentSearchInput: document.getElementById('agentSearchInput')?.value || '',
      inputEmployeeId: document.getElementById('inputEmployeeId')?.value || '',
      inputAgentName: document.getElementById('inputAgentName')?.value || '',
      inputAgentEmail: document.getElementById('inputAgentEmail')?.value || '',
      inputSupervisor: document.getElementById('inputSupervisor')?.value || '',
      inputShiftSkill: document.getElementById('inputShiftSkill')?.value || '',
      inputChannel: document.getElementById('inputChannel')?.value || 'Voz',
      inputProduct: document.getElementById('inputProduct')?.value || 'Cajuí Fibra',
      inputCustomerId: document.getElementById('inputCustomerId')?.value || '',
      inputCustomerName: document.getElementById('inputCustomerName')?.value || '',
      inputProtocol: document.getElementById('inputProtocol')?.value || '',
      inputContactDate: document.getElementById('inputContactDate')?.value || '',
      inputContactTime: document.getElementById('inputContactTime')?.value || '',
      inputPillar: document.getElementById('inputPillar')?.value || 'Sem Desvio (Conforme)',
      inputCauseReason: document.getElementById('inputCauseReason')?.value || '',
      inputCauseSubreason: document.getElementById('inputCauseSubreason')?.value || '',
      inputCauseComment: document.getElementById('inputCauseComment')?.value || '',
      inputTabulation: document.getElementById('inputTabulation')?.value || 'Correta',
      inputTier1Scope: document.getElementById('inputTier1Scope')?.value || 'Sim',
      inputDepartment: document.getElementById('inputDepartment')?.value || 'Só do Operador',
      inputCsatInvited: document.getElementById('inputCsatInvited')?.value || 'Sim',
      inputManualNcg: document.getElementById('inputManualNcg')?.value || '',
      inputStrengths: document.getElementById('inputStrengths')?.value || '',
      inputImprovements: document.getElementById('inputImprovements')?.value || '',
      inputAgentMessage: document.getElementById('inputAgentMessage')?.value || '',
    },
  };
  try {
    localStorage.setItem(key, JSON.stringify(draft));
    const pill = document.getElementById('autosavePill');
    if (pill) {
      pill.textContent = `Rascunho salvo às ${draft.saved_at}`;
      pill.classList.remove('hidden');
    }
  } catch (e) {}
}

function clearDraft() {
  const key = draftStorageKey();
  if (key) localStorage.removeItem(key);
  document.getElementById('autosavePill')?.classList.add('hidden');
  document.getElementById('draftRestoredBar')?.classList.add('hidden');
}

function discardDraftAndRestart() {
  clearDraft();
  resetNewEvaluationWizard();
  showToast('Rascunho descartado. Nova monitoria iniciada em branco.');
}

function tryRestoreDraft() {
  const key = draftStorageKey();
  if (!key) return false;
  const raw = localStorage.getItem(key);
  if (!raw) return false;
  try {
    const d = JSON.parse(raw);
    const sc = state.scorecards.find(s => s.scorecard_id === d.scorecard_id);
    if (!sc) return false;
    resetNewEvaluationWizard(true);
    state.selectedScorecard = sc;
    state.uploadedMedia = d.uploadedMedia || { url: '', filename: '', type: '', transcript: '', engine: '' };
    state.aiAnalysis = d.aiAnalysis || { customer_name: '', detected_reason: '', critical_alerts: [], suggested_items: [] };
    state.copilotHistory = Array.isArray(d.copilotHistory) ? d.copilotHistory : [];
    state.aiAssistEnabled = d.aiAssistEnabled !== false;
    state.itemAnswers = d.itemAnswers || {};
    state.stopwatchSec = Number(d.stopwatchSec || 0);
    document.getElementById('selectedScorecardTitle').textContent = sc.name;
    const f = d.fields || {};
    Object.keys(f).forEach(id => {
      const el = document.getElementById(id);
      if (el && id !== 'inputPillar' && id !== 'inputCauseReason' && id !== 'inputCauseSubreason') el.value = f[id];
    });
    populatePrimaryClassificationOptions(f.inputPillar, f.inputCauseReason, f.inputCauseSubreason);
    if (state.uploadedMedia.filename) {
      document.getElementById('dropzoneTitle').textContent = `Arquivo anexado: ${state.uploadedMedia.filename}`;
    }
    document.getElementById('draftRestoredBar').classList.remove('hidden');
    if (d.step === 4 && f.inputEmployeeId && f.inputAgentName) {
      openEvaluationWorkspace(true);
    } else if (d.step === 3 && f.inputEmployeeId && f.inputAgentName) {
      openTranscriptReviewStep();
    } else {
      setWizardStep(2);
    }
    return true;
  } catch (e) {
    return false;
  }
}

function updateCauseReasonOptions(presetReason = '', presetSub = '') {
  const scId = state.selectedScorecard?.scorecard_id || 'SC-VOICE';
  const tax = getActiveTaxonomyForScorecard(scId);
  const pillar = document.getElementById('inputPillar')?.value || Object.keys(tax.map)[0];
  const reasons = Object.keys(tax.map[pillar] || { 'Outro': ['Outro'] });
  const selR = document.getElementById('inputCauseReason');
  if (!selR) return;
  selR.innerHTML = reasons.map(r => `<option ${r === presetReason ? 'selected' : ''}>${escapeHtml(r)}</option>`).join('');
  updateCauseSubreasonOptions(presetSub);
}

function updateCauseSubreasonOptions(presetSub = '') {
  const scId = state.selectedScorecard?.scorecard_id || 'SC-VOICE';
  const tax = getActiveTaxonomyForScorecard(scId);
  const pillar = document.getElementById('inputPillar')?.value || Object.keys(tax.map)[0];
  const reason = document.getElementById('inputCauseReason')?.value || '';
  const subs = (tax.map[pillar] && tax.map[pillar][reason]) || ['Geral'];
  const selS = document.getElementById('inputCauseSubreason');
  if (!selS) return;
  selS.innerHTML = subs.map(s => `<option ${s === presetSub ? 'selected' : ''}>${escapeHtml(s)}</option>`).join('');
}

function resetNewEvaluationWizard(preserveDraftBar = false) {
  state.editingId = null;
  state.selectedScorecard = null;
  state.uploadedMedia = { url: '', filename: '', type: '', transcript: '', engine: '' };
  state.currentAgentKpis = null;
  state.editingKpisInline = false;
  renderAgentKpiStrips();
  ['fcrFirstProtocol', 'fcrSecondProtocol', 'fcrRootCause', 'fcrJourneySummary'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });
  if (document.getElementById('inputIsConfidential')) document.getElementById('inputIsConfidential').checked = false;
  state.isAboveTarget = false;
  updateAboveTargetButtonUi();
  state.aiAnalysis = { customer_name: '', detected_reason: '', critical_alerts: [], suggested_items: [], suggested_pillar: '', suggested_cause_comment: '' };
  state.copilotHistory = [];
  state.transcriptEditMode = false;
  state.itemAnswers = {};
  if (!preserveDraftBar) document.getElementById('draftRestoredBar')?.classList.add('hidden');
  document.getElementById('sttEngineBadge').classList.add('hidden');
  document.getElementById('aiCriticalAlertsBanner')?.classList.add('hidden');
  document.getElementById('transcriptEditTools')?.classList.add('hidden');
  const hint = document.getElementById('aiStatusHint');
  if (hint) {
    hint.innerHTML = state.aiStatus.configured
      ? `Motor IA ativo: <b style="color:var(--brand-dark)">${escapeHtml(state.aiStatus.provider.toUpperCase())}</b> · RAG: ${state.aiStatus.kb_articles_indexed} artigos KB`
      : `<span style="color:var(--warning)">IA ainda não conectada — configure em <b>Configurações de IA</b> para STT real e Copiloto.</span>`;
  }
  document.getElementById('saveEvaluationBtn').innerHTML = '<svg class="icon icon-sm" viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"/></svg> Finalizar &amp; Registrar Monitoria';
  document.getElementById('dropzoneTitle').textContent = 'Clique ou arraste aqui a gravação (.wav/.mp3/.m4a) ou conversa de chat (.txt/.json)';
  document.getElementById('dropzoneSubtitle').textContent = 'Áudios passam por Speech-to-Text real da IA configurada (Groq Whisper / Gemini / Local).';
  ['agentSearchInput', 'inputEmployeeId', 'inputAgentName', 'inputAgentEmail', 'inputSupervisor', 'inputShiftSkill', 'inputCustomerId', 'inputCustomerName', 'inputProtocol', 'inputCauseComment', 'inputStrengths', 'inputImprovements', 'inputAgentMessage', 'copilotQuestion'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.value = '';
  });
  populatePrimaryClassificationOptions();
  document.getElementById('inputManualNcg').value = '';
  document.getElementById('inputTabulation').value = 'Correta';
  document.getElementById('inputTier1Scope').value = 'Sim';
  document.getElementById('inputDepartment').value = 'Só do Operador';
  document.getElementById('inputCsatInvited').value = 'Sim';
  if (document.getElementById('fcrSameReason')) document.getElementById('fcrSameReason').value = 'Sim';
  if (document.getElementById('fcrResolvedSecond')) document.getElementById('fcrResolvedSecond').value = 'Sim';
  if (document.getElementById('fcrInterval')) document.getElementById('fcrInterval').value = 'Menor que 1h';
  state.audioHeardSeconds = new Set();
  state.audioListenedComplete = false;
  document.getElementById('step1ManageScorecardsBtn')?.classList.toggle('hidden', !hasPermission('manage_users'));
  updateCauseReasonOptions();
  document.getElementById('inputContactDate').value = new Date().toISOString().slice(0, 10);
  document.getElementById('inputContactTime').value = '';
  state.selectedAgentShift = null;
  state.contactTimeImported = false;
  document.getElementById('shiftTimeWarning')?.classList.add('hidden');
  const shHint = document.getElementById('shiftWindowHint');
  if (shHint) shHint.textContent = '';
  renderCopilotThread();

  document.getElementById('scorecardsGrid').innerHTML = state.scorecards.map(sc => `
    <div class="scorecard-tile" onclick="selectScorecard('${escapeHtml(sc.scorecard_id)}')">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:6px;flex-wrap:wrap">
        <span class="badge ${sc.default_channel === 'Voz' ? 'badge-voice' : 'badge-chat'}">${getChannelIconSvg(sc.default_channel)} ${escapeHtml(sc.default_channel)}</span>
        <span class="type-badge">${escapeHtml(sc.scorecard_type || 'Qualidade QA')}</span>
      </div>
      <h3>${escapeHtml(sc.name)}</h3>
      <p>${escapeHtml(sc.description)}</p>
      <div style="font-size:12px;font-weight:700;color:var(--brand-dark);display:flex;align-items:center;justify-content:space-between;gap:5px">
        <span style="display:inline-flex;align-items:center;gap:5px">Usar esta ficha <svg class="icon icon-sm" viewBox="0 0 24 24"><line x1="5" y1="12" x2="19" y2="12"/><polyline points="12 5 19 12 12 19"/></svg></span>
        <span style="font-size:11px;color:var(--text-muted);font-weight:600">${sc.sections.reduce((acc, s) => acc + s.items.length, 0)} itens</span>
      </div>
    </div>`).join('');

  setWizardStep(1);
}

function setWizardStep(step) {
  state.currentWizardStep = step;
  document.getElementById('wizardStep1')?.classList.toggle('hidden', step !== 1);
  document.getElementById('wizardStep2')?.classList.toggle('hidden', step !== 2);
  document.getElementById('wizardStepReview')?.classList.toggle('hidden', step !== 3);
  document.getElementById('wizardStep3')?.classList.toggle('hidden', step !== 4);
  [1, 2, 3, 4].forEach(i => {
    const chip = document.getElementById(`stepChip${i}`);
    if (!chip) return;
    chip.classList.remove('active', 'done');
    if (i < step) chip.classList.add('done');
    if (i === step) chip.classList.add('active');
  });
  if (step !== 4) stopStopwatch();
  if (step >= 2) saveDraft();
}

function triggerReplaceMedia() {
  const inp = document.getElementById('mediaFileInput');
  if (inp) { inp.value = ''; inp.click(); }
}

function setReviewAudioSpeed(rate) {
  const p = document.getElementById('reviewAudioPlayer');
  if (p) p.playbackRate = Number(rate) || 1;
  setAudioSpeed(rate);
}

function computeClientSilenceMetrics(rawText) {
  const low = (rawText || '').toLowerCase();
  const ch = (document.getElementById('inputChannel')?.value || '').toLowerCase();
  const isDigitalAsync = (state.uploadedMedia?.type === 'chat')
    || (ch && !['voz', 'telefone', '0800'].includes(ch))
    || low.includes('[blip') || low.includes('[postagem pública') || low.includes('[ouvidoria') || low.includes('bot caju');
  if (isDigitalAsync) return { opening_delay_sec: 0, opening_late: false, max_silence_gap_sec: 0, silence_gaps: [], has_abandonment_gt60: false, is_digital_async: true };
  const turns = parseTranscriptTurns(rawText).filter(t => !t.speaker.toLowerCase().includes('sistema'));
  if (!turns.length) return { opening_delay_sec: 0, opening_late: false, max_silence_gap_sec: 0, silence_gaps: [], has_abandonment_gt60: false };
  const firstOp = turns.find(t => t.speaker.toLowerCase().includes('operador')) || turns[0];
  const opening = parseTimestampToSec(firstOp.ts);
  const gaps = [];
  let maxGap = 0;
  for (let i = 1; i < turns.length; i++) {
    const diff = Math.max(0, parseTimestampToSec(turns[i].ts) - parseTimestampToSec(turns[i - 1].ts));
    if (diff > maxGap) maxGap = diff;
    if (diff >= 30) gaps.push({ from_ts: turns[i - 1].ts, to_ts: turns[i].ts, seconds: diff, severity: diff > 60 ? 'ncg' : 'warning' });
  }
  return { opening_delay_sec: opening, opening_late: opening > 5, max_silence_gap_sec: maxGap, silence_gaps: gaps, has_abandonment_gt60: gaps.some(g => g.seconds > 60) };
}

function renderSilenceTelemetry(targetId, metrics) {
  const el = document.getElementById(targetId);
  if (!el) return;
  const m = metrics || computeClientSilenceMetrics(state.uploadedMedia.transcript);
  const aq = state.aiAnalysis?.audio_quality || {};
  const audioIssues = Array.isArray(aq.issues) ? aq.issues : [];
  if (!m.opening_late && !(m.silence_gaps && m.silence_gaps.length) && !audioIssues.length) {
    el.classList.add('hidden');
    return;
  }
  const pills = [];
  if (m.opening_late) {
    pills.push(`<span class="badge badge-warning">Abertura tardia: ${m.opening_delay_sec}s (regra Cajuí: ≤ 5s)</span>`);
  }
  (m.silence_gaps || []).forEach(g => {
    const cls = g.seconds > 60 ? 'badge-danger' : 'badge-warning';
    const lbl = g.seconds > 60 ? `NCG-02 · Abandono >60s: ${g.seconds}s (${g.from_ts} → ${g.to_ts})` : `Silêncio prolongado: ${g.seconds}s (${g.from_ts} → ${g.to_ts})`;
    pills.push(`<span class="badge ${cls}">${escapeHtml(lbl)}</span>`);
  });
  audioIssues.forEach(iss => {
    pills.push(`<span class="badge" style="background:#EDE9FE;color:#5B21B6;border:1px solid #C4B5FD">🎧 Áudio/Ruído: ${escapeHtml(iss)}</span>`);
  });
  el.classList.remove('hidden');
  el.innerHTML = `<div style="background:#FFF8F0;border:1px solid #F0D27A;border-radius:10px;padding:8px 10px;display:flex;gap:6px;flex-wrap:wrap;align-items:center">
    <strong style="font-size:11.5px;color:#8A5600">Telemetria de Áudio &amp; Silêncio:</strong> ${pills.join(' ')}
  </div>`;
}

function updateAboveTargetButtonUi() {
  const btn = document.getElementById('aboveTargetBtn');
  const lbl = document.getElementById('aboveTargetLabel');
  if (!btn || !lbl) return;
  btn.classList.toggle('active', Boolean(state.isAboveTarget));
  lbl.textContent = state.isAboveTarget ? '★ Atendimento Acima da Meta' : 'Marcar Acima da Meta';
}

function toggleAboveTarget() {
  state.isAboveTarget = !state.isAboveTarget;
  updateAboveTargetButtonUi();
  saveDraft();
  showToast(state.isAboveTarget ? 'Atendimento marcado como ★ Acima da Meta (Destaque QA)!' : 'Marcação Acima da Meta removida.');
}

function openTranscriptReviewStep() {
  const empId = document.getElementById('inputEmployeeId').value.trim();
  const agentName = document.getElementById('inputAgentName').value.trim();
  if (!empId || !agentName) { showToast('Informe a matrícula e o nome completo do colaborador avaliado.'); return; }
  const rAudio = document.getElementById('reviewAudioBox');
  const rPlayer = document.getElementById('reviewAudioPlayer');
  if (state.uploadedMedia.type === 'audio' && state.uploadedMedia.url) {
    rAudio.classList.remove('hidden');
    document.getElementById('reviewAudioFileName').textContent = state.uploadedMedia.filename;
    if (rPlayer.src !== new URL(state.uploadedMedia.url, window.location.origin).href) rPlayer.src = state.uploadedMedia.url;
  } else {
    rAudio.classList.add('hidden');
  }
  renderSilenceTelemetry('silenceTelemetryReview');
  renderTranscript('reviewTranscriptStream', state.uploadedMedia.transcript, 'all', true);
  setWizardStep(3);
}

function addTranscriptTurn() {
  const turns = parseTranscriptTurns(state.uploadedMedia.transcript);
  const lastTs = turns.length ? turns[turns.length - 1].ts : '[00:00]';
  turns.push({ ts: lastTs, speaker: 'Operador', text: '' });
  state.uploadedMedia.transcript = serializeTranscriptTurns(turns);
  renderTranscript('reviewTranscriptStream', state.uploadedMedia.transcript, 'all', true);
  renderTranscript('transcriptStream', state.uploadedMedia.transcript, 'all', state.transcriptEditMode);
  saveDraft();
}

function removeTranscriptTurn(idx) {
  const turns = parseTranscriptTurns(state.uploadedMedia.transcript);
  turns.splice(idx, 1);
  state.uploadedMedia.transcript = serializeTranscriptTurns(turns);
  renderTranscript('reviewTranscriptStream', state.uploadedMedia.transcript, 'all', true);
  renderTranscript('transcriptStream', state.uploadedMedia.transcript, 'all', state.transcriptEditMode);
  renderSilenceTelemetry('silenceTelemetryReview');
  renderSilenceTelemetry('silenceTelemetryStep4');
  saveDraft();
}

function updateTurnTimestamp(idx, newTs) {
  const turns = parseTranscriptTurns(state.uploadedMedia.transcript);
  if (!turns[idx]) return;
  const cleaned = newTs.startsWith('[') ? newTs : `[${newTs}]`;
  turns[idx].ts = cleaned;
  state.uploadedMedia.transcript = serializeTranscriptTurns(turns);
  renderSilenceTelemetry('silenceTelemetryReview');
  renderSilenceTelemetry('silenceTelemetryStep4');
  saveDraft();
}

async function confirmTranscriptAndOpenEvaluation(runAiNow = true) {
  const btn = document.getElementById('confirmReviewAiBtn');
  let shouldAutoApplyAi = false;
  if (runAiNow && (state.uploadedMedia.transcript || '').trim()) {
    if (btn) { btn.disabled = true; btn.textContent = 'Analisando transcrição corrigida com IA...'; }
    setGlobalBusyOverlay(true, 'Analisando transcrição com IA (RAG + NCG + Devolutiva)...', 'Checando regras da KB, silêncio e preparando marcações');
    showToast('Analisando transcrição revisada (RAG KB + Regras de Fraude + Silêncio + NCG)...');
    try {
      const res = await apiRequest('/api/media/reanalyze', {
        method: 'POST',
        body: JSON.stringify({
          transcript: state.uploadedMedia.transcript,
          issue_note: (document.getElementById('reviewSttIssueNote')?.value || '').trim(),
          filename: state.uploadedMedia.filename,
          scorecard_items: getFlatScorecardItems(),
        }),
      });
      state.aiAnalysis = res.ai_analysis || { customer_name: '', detected_reason: '', critical_alerts: [], suggested_items: [] };
      const rm = res.resolved_metadata || {};
      if (rm.customer_id && !document.getElementById('inputCustomerId').value.trim()) document.getElementById('inputCustomerId').value = rm.customer_id;
      if (rm.customer_name && !document.getElementById('inputCustomerName').value.trim()) document.getElementById('inputCustomerName').value = rm.customer_name;
      if (rm.protocol && !document.getElementById('inputProtocol').value.trim()) document.getElementById('inputProtocol').value = rm.protocol;
      if (rm.product) selectMatchingOption('inputProduct', rm.product);
      shouldAutoApplyAi = Boolean(state.aiAssistEnabled);
      playNotificationBeep('upload_done');
    } catch (err) {
      playNotificationBeep('error');
      showToast(`Aviso na análise IA: ${err.message}`);
    } finally {
      setGlobalBusyOverlay(false);
      if (btn) { btn.disabled = false; btn.textContent = 'Confirmar Transcrição & Analisar com IA →'; }
    }
  }
  openEvaluationWorkspace(false, shouldAutoApplyAi);
}

async function runAiAndMarkErrorsOnForm() {
  setGlobalBusyOverlay(true, 'IA reanalisando e marcando ficha...', 'Preenchendo NCGs, pontos fortes, oportunidades e recado');
  showToast('IA reanalisando a transcrição atual e preenchendo NCGs, devolutiva e recado...');
  try {
    const res = await apiRequest('/api/media/reanalyze', {
      method: 'POST',
      body: JSON.stringify({
        transcript: state.uploadedMedia.transcript,
        issue_note: '',
        filename: state.uploadedMedia.filename,
        scorecard_items: getFlatScorecardItems(),
      }),
    });
    state.aiAnalysis = res.ai_analysis || { customer_name: '', detected_reason: '', critical_alerts: [], suggested_items: [] };
    renderSilenceTelemetry('silenceTelemetryStep4', res.silence_metrics);
    renderCriticalAlertsBanner();
    applyAllAiMarks(false);
    playNotificationBeep('upload_done');
  } catch (err) {
    playNotificationBeep('error');
    showToast(`Erro na análise IA: ${err.message}`);
  } finally {
    setGlobalBusyOverlay(false);
  }
}

function resetAllItemsToCompliant() {
  Object.values(state.itemAnswers).forEach(it => {
    it.answer = 'Conforme';
    it.comment = '';
  });
  const ncgEl = document.getElementById('inputManualNcg');
  if (ncgEl) ncgEl.value = '';
  state.aiAnalysis = Object.assign({}, state.aiAnalysis || {}, { critical_alerts: [], suggested_items: [] });
  renderCriticalAlertsBanner();
  renderScorecardSections();
  populatePrimaryClassificationOptions();
  recalculateScore();
  saveDraft();
  showToast('Ficha redefinida para 100% Conforme (Sem Desvio / Sem Erros)!');
}

function enforceRootCausePillarRule(currentScore = 100) {
  const sel = document.getElementById('inputPillar');
  const hint = document.getElementById('pillarRequiredHint');
  if (!sel || !state.selectedScorecard) return;
  const scId = state.selectedScorecard.scorecard_id;
  if (EXCEPTIONAL_SCORECARDS.includes(scId)) {
    if (hint) hint.textContent = '';
    return;
  }
  // ONLY FCR / CSAT / Transfer require a Responsibility Pillar even at score 100;
  // for all other scorecards, "Sem Desvio (Conforme)" is ALWAYS enabled when score === 100 (and only hints when < 100).
  const strictlyRequiresPillar = PILLAR_SCORECARDS.includes(scId);
  const noDevOpt = [...sel.options].find(o => o.value.toLowerCase().startsWith('sem '));
  if (noDevOpt) noDevOpt.disabled = strictlyRequiresPillar;
  if (hint) {
    if (strictlyRequiresPillar) {
      hint.textContent = '(Obrigatório selecionar 1 dos 5 pilares de responsabilidade)';
    } else if (Number(currentScore) < 100) {
      hint.textContent = '(Sugerido classificar o motivo ou marcar "Sem Erros (100)")';
    } else {
      hint.textContent = '';
    }
  }
  if (strictlyRequiresPillar && noDevOpt && sel.value === noDevOpt.value) {
    const firstValid = [...sel.options].find(o => !o.disabled);
    if (firstValid) {
      sel.value = firstValid.value;
      updateCauseReasonOptions();
    }
  }
}

function selectScorecard(scorecardId) {
  state.selectedScorecard = state.scorecards.find(s => s.scorecard_id === scorecardId);
  if (!state.selectedScorecard) return;
  document.getElementById('selectedScorecardTitle').innerHTML = `${getChannelIconSvg(state.selectedScorecard.default_channel)} ${escapeHtml(state.selectedScorecard.name)} <span class="type-badge" style="margin-left:6px">${escapeHtml(state.selectedScorecard.scorecard_type || '')}</span>`;
  selectMatchingOption('inputChannel', state.selectedScorecard.default_channel);
  if (scorecardId === 'SC-AI-QA') {
    document.getElementById('inputEmployeeId').value = 'BOT-CAJU';
    document.getElementById('inputAgentName').value = 'Assistente Virtual Caju (IA · Blip)';
    document.getElementById('inputAgentEmail').value = 'bot.caju@cajuifibra.com.br';
    document.getElementById('inputSupervisor').value = 'Squad IA Conversacional & CX';
    document.getElementById('inputShiftSkill').value = '24x7 · Autoatendimento IA (Blip)';
    selectMatchingOption('inputChannel', 'Bot Caju');
  }
  setWizardStep(2);
}

function getFlatScorecardItems() {
  if (!state.selectedScorecard) return [];
  return state.selectedScorecard.sections.flatMap(sec => sec.items || []);
}

async function handleMediaUpload(file) {
  if (!file) return;
  setMediaLoadingState(true, file.name);
  showToast('Carregando arquivo e gerando transcrição...');
  const bytes = new Uint8Array(await file.arrayBuffer());
  let binary = '';
  for (let i = 0; i < bytes.length; i += 0x8000) {
    binary += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
  }
  try {
    const res = await apiRequest('/api/media/upload', {
      method: 'POST',
      body: JSON.stringify({
        filename: file.name,
        content_base64: btoa(binary),
        scorecard_items: getFlatScorecardItems(),
        skip_ai_analysis: true,
      }),
    });
    setMediaLoadingState(false, file.name, false);
    state.uploadedMedia = { url: res.media_url, filename: res.filename, type: res.media_type, transcript: res.transcript, engine: res.transcription_engine || '' };
    state.aiAnalysis = res.ai_analysis || { customer_name: '', detected_reason: '', critical_alerts: [] };
    document.getElementById('dropzoneTitle').textContent = `✓ Arquivo carregado: ${res.filename}`;
    document.getElementById('dropzoneSubtitle').textContent = res.latency_ms
      ? `Processado em tempo real via ${res.transcription_engine} (${res.latency_ms} ms).${state.aiAnalysis.customer_name ? ` Cliente identificado: ${state.aiAnalysis.customer_name}.` : ''}`
      : `Processado via ${res.transcription_engine || 'importação direta'}.`;
    const badge = document.getElementById('sttEngineBadge');
    if (badge && res.transcription_engine) {
      badge.textContent = res.latency_ms ? `${res.transcription_engine} · ${res.latency_ms} ms` : res.transcription_engine;
      badge.className = `badge ${res.transcription_engine.includes('não configurada') ? 'badge-warning' : 'badge-success'}`;
    }
    const m = res.metadata || {};
    if (m.agent_employee_id) {
      if (m.agent_employee_id.toUpperCase() === 'BOT-CAJU') {
        document.getElementById('inputEmployeeId').value = 'BOT-CAJU';
        document.getElementById('inputAgentName').value = 'Assistente Virtual Caju (IA · Blip)';
        document.getElementById('inputAgentEmail').value = 'bot.caju@cajuifibra.com.br';
        document.getElementById('inputSupervisor').value = 'Squad IA Conversacional & CX';
        document.getElementById('inputShiftSkill').value = '24x7 · Autoatendimento IA (Blip)';
      } else {
        const hit = state.agents.find(a => a.employee_id.toUpperCase() === m.agent_employee_id.toUpperCase());
        if (hit) {
          fillAgentFields(hit);
          document.getElementById('agentSearchInput').value = `${hit.employee_id} · ${hit.full_name} (${hit.corporate_email})`;
        } else {
          document.getElementById('inputEmployeeId').value = m.agent_employee_id;
          if (m.agent_name) document.getElementById('inputAgentName').value = m.agent_name;
          if (m.supervisor_name) document.getElementById('inputSupervisor').value = m.supervisor_name;
        }
      }
    }
    if (m.channel) selectMatchingOption('inputChannel', m.channel);
    if (m.product) selectMatchingOption('inputProduct', m.product);
    if (m.customer_id) document.getElementById('inputCustomerId').value = m.customer_id;
    if (m.customer_name) document.getElementById('inputCustomerName').value = m.customer_name;
    if (m.protocol) document.getElementById('inputProtocol').value = m.protocol;
    if (m.contact_date) document.getElementById('inputContactDate').value = m.contact_date;
    if (m.contact_time) {
      document.getElementById('inputContactTime').value = m.contact_time;
      state.contactTimeImported = true;
      checkShiftTimeConsistency();
    }
    if (m.fcr_second_protocol && document.getElementById('fcrSecondProtocol')) {
      document.getElementById('fcrSecondProtocol').value = m.fcr_second_protocol;
    }
    if (m.fcr_interval && document.getElementById('fcrInterval')) {
      selectMatchingOption('fcrInterval', m.fcr_interval);
    }
    if (m.fcr_second_channel && document.getElementById('fcrSecondChannel')) {
      selectMatchingOption('fcrSecondChannel', m.fcr_second_channel);
    }
    if (m.fcr_resolved_second && document.getElementById('fcrResolvedSecond')) {
      selectMatchingOption('fcrResolvedSecond', m.fcr_resolved_second);
    }
    state.audioHeardSeconds = new Set();
    state.audioListenedComplete = res.media_type !== 'audio';
    if (state.selectedScorecard?.scorecard_id === 'SC-FCR24' && m.customer_id) {
      autoLookupFcrReturnContact(true);
    }
    if (state.currentWizardStep === 3) {
      openTranscriptReviewStep();
    } else if (state.currentWizardStep === 4) {
      openEvaluationWorkspace(true);
    }
    saveDraft();
    playNotificationBeep('upload_done');
    showToast('Áudio/conversa carregado com sucesso! Clique em "Revisar Transcrição" para conferir antes da análise da IA.');
  } catch (err) {
    setMediaLoadingState(false, file.name, true, err.message);
    playNotificationBeep('error');
    showToast(`Erro ao anexar arquivo: ${err.message}`);
  }
}

function startStopwatch(initialSec = 0) {
  stopStopwatch();
  state.stopwatchSec = initialSec;
  document.getElementById('stopwatchLabel').textContent = formatDuration(state.stopwatchSec);
  document.getElementById('stopwatchBadge').classList.remove('hidden');
  state.stopwatchTimer = setInterval(() => {
    state.stopwatchSec += 1;
    document.getElementById('stopwatchLabel').textContent = formatDuration(state.stopwatchSec);
  }, 1000);
}

function stopStopwatch() {
  if (state.stopwatchTimer) { clearInterval(state.stopwatchTimer); state.stopwatchTimer = null; }
  document.getElementById('stopwatchBadge').classList.add('hidden');
}

function openEvaluationWorkspace(fromRestore = false, autoApplyAi = false) {
  const empId = document.getElementById('inputEmployeeId').value.trim();
  const agentName = document.getElementById('inputAgentName').value.trim();
  if (!empId || !agentName) { showToast('Informe a matrícula e o nome completo do colaborador avaliado.'); return; }

  document.getElementById('scorecardHeaderLabel').textContent = state.selectedScorecard.name;
  document.getElementById('contactMetaSummary').innerHTML = `
    <b>Operador:</b> ${escapeHtml(agentName)} (${escapeHtml(empId)}) · <b>Canal:</b> ${escapeHtml(document.getElementById('inputChannel').value)} · <b>Produto:</b> ${escapeHtml(document.getElementById('inputProduct').value)}<br>
    <b>Cliente:</b> ${escapeHtml(document.getElementById('inputCustomerName').value || '—')} (${escapeHtml(document.getElementById('inputCustomerId').value || '—')}) · <b>Protocolo:</b> ${escapeHtml(document.getElementById('inputProtocol').value || '—')} · <b>Data:</b> ${escapeHtml(document.getElementById('inputContactDate').value)} ${escapeHtml(document.getElementById('inputContactTime').value)}`;

  const audioBox = document.getElementById('audioPlayerContainer');
  const player = document.getElementById('audioPlayer');
  if (state.uploadedMedia.type === 'audio' && state.uploadedMedia.url) {
    audioBox.classList.remove('hidden');
    document.getElementById('audioFileName').textContent = state.uploadedMedia.filename;
    if (player.src !== new URL(state.uploadedMedia.url, window.location.origin).href) {
      player.src = state.uploadedMedia.url;
      state.audioHeardSeconds = new Set();
      state.audioListenedComplete = Boolean(state.editingId);
    }
    setupAudioTracking(player);
    setAudioSpeed(state.audioPlaybackSpeed || 1);
    updateAudioListenBadge(player);
  } else {
    audioBox.classList.add('hidden');
    player.removeAttribute('src');
    state.audioListenedComplete = true;
  }

  renderTranscript('transcriptStream', state.uploadedMedia.transcript, 'all', state.transcriptEditMode);
  const scId = state.selectedScorecard.scorecard_id;
  const isFcr = scId === 'SC-FCR24';
  const isSilent = scId === 'SC-SILENT-SCREEN';
  document.getElementById('fcrDetailsCard')?.classList.toggle('hidden', !isFcr);
  if (isFcr) {
    const protNow = document.getElementById('inputProtocol').value.trim();
    if (protNow) document.getElementById('fcrFirstProtocol').value = protNow;
    if (!document.getElementById('fcrSecondProtocol').value.trim() && document.getElementById('inputCustomerId').value.trim()) {
      autoLookupFcrReturnContact(true);
    }
  }
  const confBar = document.getElementById('confidentialBarStep3');
  if (confBar) {
    const showConf = isSilent || scId === 'SC-FRAUD' || ['coordinator', 'qa_analyst'].includes(state.user?.role);
    confBar.classList.toggle('hidden', !showConf);
    if (isSilent && !state.editingId && !fromRestore) {
      document.getElementById('inputIsConfidential').checked = true;
    }
  }
  if (!fromRestore && !state.editingId) {
    populatePrimaryClassificationOptions();
  }
  renderSilenceTelemetry('silenceTelemetryStep4', state.aiAnalysis?.silence_metrics);
  renderAgentKpiStrips();
  renderScorecardSections();
  const tog = document.getElementById('aiAssistToggle');
  if (tog) tog.checked = state.aiAssistEnabled;
  toggleAiAssist(state.aiAssistEnabled, true);
  renderCopilotThread();

  if (autoApplyAi && state.aiAssistEnabled && !state.editingId) {
    applyAllAiMarks(true);
  } else {
    recalculateScore();
  }
  setWizardStep(4);
  startStopwatch((state.editingId || fromRestore) ? state.stopwatchSec : 0);
}

function toggleAiAssist(enabled, silent = false) {
  state.aiAssistEnabled = Boolean(enabled);
  document.getElementById('copilotPanel')?.classList.toggle('hidden', !state.aiAssistEnabled);
  document.querySelectorAll('#wizardStep3 .btn-ai').forEach(b => {
    if (b.id !== 'toggleEditTranscriptBtn') b.classList.toggle('hidden', !state.aiAssistEnabled);
  });
  renderCriticalAlertsBanner();
  if (!silent) {
    saveDraft();
    showToast(state.aiAssistEnabled ? 'Ajuda da IA ativada.' : 'Ajuda da IA desativada — modo avaliação manual.');
  }
}

function renderCriticalAlertsBanner() {
  const banner = document.getElementById('aiCriticalAlertsBanner');
  if (!state.aiAssistEnabled) { banner.classList.add('hidden'); return; }
  const alerts = (state.aiAnalysis && state.aiAnalysis.critical_alerts) || [];
  const sugItems = (state.aiAnalysis && state.aiAnalysis.suggested_items) || [];
  if (!alerts.length && !sugItems.length) { banner.classList.add('hidden'); return; }
  banner.classList.remove('hidden');
  const firstAlert = alerts[0] || {};
  banner.innerHTML = `
    <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap;margin-bottom:6px">
      <strong style="color:var(--danger);font-size:12.5px">ALERTA DA IA · ${alerts.length ? `${alerts.length} erro(s) grave(s)` : 'Desvios'} detectado(s) na transcrição</strong>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button type="button" class="btn btn-ghost btn-sm" style="border-color:#E5A5A5;color:var(--danger)" onclick="openAiCalibrationModal('${escapeHtml(firstAlert.ncg_code || '')}', '${escapeHtml((firstAlert.evidence || '').slice(0, 220).replace(/'/g, ''))}')">Reportar Erro / Sugerir Regra IA</button>
        <button type="button" class="btn btn-danger btn-sm" onclick="applyAllAiMarks()">Sinalizar &amp; Marcar Campos na Ficha (${sugItems.length || alerts.length})</button>
      </div>
    </div>
    ${alerts.map(a => `
      <div style="padding:6px 0;border-top:1px dashed #F0C2C2;font-size:12px">
        <span class="badge badge-danger">${escapeHtml(a.ncg_code || 'NCG')}</span>
        <b>${escapeHtml(a.title)}</b> (${escapeHtml(a.speaker || 'Operador')})<br>
        <span style="color:var(--text-muted)">Trecho: "${escapeHtml(a.evidence || '')}"</span>
      </div>`).join('')}
    ${sugItems.length ? `<div style="padding-top:6px;border-top:1px dashed #F0C2C2;font-size:11.5px;color:var(--text-muted)"><b>Itens sugeridos para marcação/zeramento:</b> ${sugItems.map(s => { const it = getFlatScorecardItems().find(x => x.id === s.id); const lbl = it?.code ? `Item ${it.code}` : s.id; return `<b>${escapeHtml(lbl)}</b> → ${escapeHtml(s.answer)}`; }).join(' · ')}</div>` : ''}`;
}

function openAiCalibrationModal(presetNcg = '', presetExcerpt = '') {
  const canAutoApprove = hasPermission('manage_users');
  const scId = state.selectedScorecard?.scorecard_id || '';
  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--border);padding-bottom:12px;margin-bottom:14px">
      <div>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:18px;color:var(--sidebar-bg)">Reportar Erro da IA &amp; Sugerir Regra de Calibração</h2>
        <span style="font-size:12px;color:var(--text-muted)">Sugestões aprovadas pela Analista ou Coordenação passam a orientar automaticamente todas as próximas análises da IA.</span>
      </div>
      <button class="btn btn-ghost btn-sm" onclick="closeModal()">Fechar</button>
    </div>

    <div class="grid-2">
      <div class="field">
        <label>Tipo de Ajuste</label>
        <select id="calSugType">
          <option value="Falso Positivo da IA">Falso Positivo (IA marcou erro que NÃO é erro)</option>
          <option value="Falso Negativo da IA">Falso Negativo (IA deixou passar um erro real)</option>
          <option value="Linguagem / Sugestão de Fala">Ajuste na Devolutiva / Sugestão de Fala (sem citar código KB)</option>
          <option value="Nova Regra de Negócio / KB">Nova Regra de Negócio / Calibração Operacional</option>
        </select>
      </div>
      <div class="field">
        <label>Código NCG / Critério Afetado (opcional)</label>
        <input id="calSugNcg" value="${escapeHtml(presetNcg)}" placeholder="Ex.: NCG-09, NCG-03, Item 1.2...">
      </div>
    </div>
    <div class="field">
      <label>Trecho da Transcrição de Referência (opcional)</label>
      <textarea id="calSugExcerpt" rows="2" placeholder="Cole aqui a fala que gerou o alerta incorreto ou esperado...">${escapeHtml(presetExcerpt)}</textarea>
    </div>
    <div class="field">
      <label>Regra Correta / Sugestão para a IA Aprender (Obrigatório)</label>
      <textarea id="calSugRule" rows="3" placeholder="Ex.: Argumentar retenção e informar com transparência sobre fidelidade/multa proporcional no cancelamento NÃO é barreira RGC Anatel (NCG-09)."></textarea>
    </div>
    ${canAutoApprove ? `
      <label style="display:inline-flex;align-items:center;gap:8px;font-size:12.5px;font-weight:700;color:var(--brand-dark);margin-bottom:14px;cursor:pointer">
        <input type="checkbox" id="calAutoApproveChk" checked style="width:16px;height:16px;accent-color:var(--brand-dark)">
        Aprovar imediatamente (Analista / Coordenação) e já ativar esta regra na IA
      </label>` : `<p style="font-size:12px;color:var(--text-muted);margin-bottom:12px">Sua sugestão será enviada para aprovação da Analista de Qualidade e da Coordenação em <b>Gestão → Calibração da IA</b>.</p>`}
    <div style="display:flex;justify-content:flex-end;gap:8px">
      <button class="btn btn-ghost" onclick="closeModal()">Cancelar</button>
      <button class="btn" onclick="submitAiCalibrationSuggestion('${escapeHtml(scId)}')">Enviar Sugestão de Calibração</button>
    </div>`;
  document.getElementById('detailModal').classList.remove('hidden');
}

async function submitAiCalibrationSuggestion(scId = '') {
  const rule = (document.getElementById('calSugRule')?.value || '').trim();
  if (!rule) { showToast('Descreva a regra ou correção sugerida para a IA.'); return; }
  try {
    const res = await apiRequest('/api/ai/calibrations', {
      method: 'POST',
      body: JSON.stringify({
        suggestion_type: document.getElementById('calSugType').value,
        affected_ncg: document.getElementById('calSugNcg').value.trim(),
        transcript_excerpt: document.getElementById('calSugExcerpt').value.trim(),
        suggested_rule: rule,
        scorecard_id: scId,
        evaluation_id: state.editingId || '',
        auto_approve: Boolean(document.getElementById('calAutoApproveChk')?.checked),
      }),
    });
    closeModal();
    try { const calRes = await apiRequest('/api/ai/calibrations'); state.pendingCalibrations = calRes.pending_count || 0; renderTopNavbar(); } catch (e) {}
    showToast(res.status === 'Aprovada'
      ? 'Regra aprovada e já ativa no cérebro da IA para todas as próximas análises!'
      : 'Sugestão enviada! Analista e Coordenação podem aprovar em Gestão → Calibração da IA.');
  } catch (err) { showToast(err.message); }
}

async function renderAiCalibrationView() {
  const res = await apiRequest('/api/ai/calibrations');
  const list = res.suggestions || [];
  state.pendingCalibrations = res.pending_count || 0;
  renderTopNavbar();
  document.getElementById('view-ai-calibration').innerHTML = `
    <div class="card">
      <div class="card-header">
        <div>
          <h2>Fila de Calibração da IA · Aprovação de Regras (${res.pending_count || 0} pendentes · ${res.approved_count || 0} ativas)</h2>
          <span style="font-size:12px;color:var(--text-muted)">Monitores reportam erros/falsos positivos diretamente nos alertas da IA; Analista e Coordenação aprovam aqui para treinar permanentemente o prompt da IA.</span>
        </div>
        <button class="btn btn-sm" onclick="openAiCalibrationModal()">+ Nova Regra de Calibração</button>
      </div>
      ${list.length ? `<div style="display:grid;gap:12px">
        ${list.map(s => {
          const stCls = s.status === 'Aprovada' ? 'badge-success' : (s.status === 'Rejeitada' ? 'badge-danger' : 'badge-warning');
          return `<div style="border:1px solid var(--border);border-radius:12px;padding:14px 16px;background:${s.status === 'Pendente' ? '#FFFDF5' : 'transparent'}">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:8px">
              <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap">
                <span class="badge ${stCls}">${escapeHtml(s.status)}</span>
                <span class="badge badge-voice">${escapeHtml(s.suggestion_type)}</span>
                ${s.affected_ncg ? `<span class="badge badge-danger">${escapeHtml(s.affected_ncg)}</span>` : ''}
                ${s.scorecard_id ? `<span class="type-badge">${escapeHtml(s.scorecard_id)}</span>` : ''}
              </div>
              <small style="color:var(--text-muted)">Enviado por <b>${escapeHtml(s.submitted_by)}</b> (${ROLE_LABELS[s.submitted_role] || s.submitted_role}) em ${escapeHtml(s.created_at)}</small>
            </div>
            ${s.transcript_excerpt ? `<div style="font-size:11.5px;color:var(--text-muted);background:var(--brand-tint);padding:6px 10px;border-radius:8px;margin-bottom:8px"><b>Trecho:</b> "${escapeHtml(s.transcript_excerpt)}"</div>` : ''}
            <div class="field" style="margin-bottom:8px">
              <label>Regra para a IA</label>
              <textarea id="calEditRule_${s.suggestion_id}" rows="2" ${s.status !== 'Pendente' ? 'readonly' : ''}>${escapeHtml(s.suggested_rule)}</textarea>
            </div>
            ${s.status === 'Pendente'
              ? `<div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                  <input id="calRevNote_${s.suggestion_id}" placeholder="Observação da aprovação/rejeição (opcional)..." style="flex:1;min-width:220px;padding:7px 10px;border:1px solid var(--border);border-radius:8px;font-size:12px">
                  <button class="btn btn-sm" onclick="reviewCalibrationSuggestion(${s.suggestion_id},'Aprovada')">✓ Aprovar &amp; Ensinar IA</button>
                  <button class="btn btn-danger btn-sm" onclick="reviewCalibrationSuggestion(${s.suggestion_id},'Rejeitada')">✕ Rejeitar</button>
                </div>`
              : `<div style="font-size:11.5px;color:var(--text-muted)">Revisado por <b>${escapeHtml(s.reviewed_by || '—')}</b> em ${escapeHtml(s.reviewed_at || '—')}${s.review_note ? ` · ${escapeHtml(s.review_note)}` : ''}</div>`}
          </div>`;
        }).join('')}
      </div>` : '<p style="color:var(--text-muted);padding:18px;text-align:center">Nenhuma sugestão de calibração registrada ainda. Clique em "Reportar Erro / Sugerir Regra IA" durante uma monitoria ou em "+ Nova Regra de Calibração".</p>'}
    </div>`;
}

async function reviewCalibrationSuggestion(sid, decision) {
  try {
    await apiRequest(`/api/ai/calibrations/${sid}/review`, {
      method: 'PUT',
      body: JSON.stringify({
        decision,
        suggested_rule: (document.getElementById(`calEditRule_${sid}`)?.value || '').trim(),
        review_note: (document.getElementById(`calRevNote_${sid}`)?.value || '').trim(),
      }),
    });
    showToast(decision === 'Aprovada' ? 'Regra aprovada! A IA já passará a seguir esta calibração.' : 'Sugestão rejeitada.');
    renderAiCalibrationView();
  } catch (err) { showToast(err.message); }
}

function parseTimestampToSec(tsStr) {
  const m = String(tsStr || '').match(/(\d{1,2}):(\d{2})/);
  return m ? (parseInt(m[1], 10) * 60 + parseInt(m[2], 10)) : 0;
}

function seekAudioTo(sec) {
  const player = document.getElementById('audioPlayer');
  if (!player || !player.src) return;
  player.currentTime = Math.max(0, Number(sec) || 0);
  player.play().catch(() => {});
}

function setAudioSpeed(rate) {
  state.audioPlaybackSpeed = Number(rate) || 1;
  const player = document.getElementById('audioPlayer');
  if (player) player.playbackRate = state.audioPlaybackSpeed;
  document.querySelectorAll('.speed-btn').forEach(b => {
    b.classList.toggle('active', Number(b.dataset.speed) === state.audioPlaybackSpeed);
  });
}

function setupAudioTracking(player) {
  if (!player || player.dataset.tracked === '1') return;
  player.dataset.tracked = '1';
  player.addEventListener('timeupdate', () => {
    if (!player.paused && player.duration && isFinite(player.duration)) {
      state.audioHeardSeconds.add(Math.floor(player.currentTime));
      const pct = Math.min(100, Math.round((state.audioHeardSeconds.size / Math.max(1, Math.floor(player.duration))) * 100));
      if (pct >= 88) state.audioListenedComplete = true;
      updateAudioListenBadge(player);
    }
    highlightPlayingTranscriptBubble(player.currentTime);
  });
  player.addEventListener('ended', () => {
    state.audioListenedComplete = true;
    updateAudioListenBadge(player);
  });
}

function updateAudioListenBadge(player) {
  const el = document.getElementById('audioListenGate');
  if (!el) return;
  if (state.audioListenedComplete) {
    el.textContent = '✓ Áudio ouvido 1x · liberado';
    el.classList.add('done');
    return;
  }
  const dur = player && player.duration && isFinite(player.duration) ? Math.max(1, Math.floor(player.duration)) : 0;
  const pct = dur ? Math.min(99, Math.round((state.audioHeardSeconds.size / dur) * 100)) : 0;
  el.textContent = `Áudio ouvido: ${pct}% · obrigatório 1x (1x a 2x)`;
  el.classList.remove('done');
}

function highlightPlayingTranscriptBubble(curSec) {
  const bubbles = [...document.querySelectorAll('#transcriptStream .bubble[data-sec]')];
  if (!bubbles.length) return;
  let active = null;
  for (const b of bubbles) {
    if (Number(b.dataset.sec) <= curSec + 0.5) active = b;
  }
  bubbles.forEach(b => b.classList.toggle('is-playing', b === active));
}

async function autoLookupFcrReturnContact(silent = false) {
  const cid = (document.getElementById('inputCustomerId')?.value || '').trim();
  const firstProt = (document.getElementById('inputProtocol')?.value || '').trim();
  if (firstProt && document.getElementById('fcrFirstProtocol')) {
    document.getElementById('fcrFirstProtocol').value = firstProt;
  }
  if (!cid) {
    if (!silent) showToast('Informe o ID do Cliente (ex.: CLI275381) para localizar o 2º atendimento (rechamada).');
    return;
  }
  try {
    const res = await apiRequest(`/api/fcr/lookup?customer_id=${encodeURIComponent(cid)}&protocol=${encodeURIComponent(firstProt)}`);
    if (!res.found) {
      if (!silent) showToast(res.message || 'Nenhum 2º atendimento (rechamada <24h) localizado para este cliente.');
      return;
    }
    if (res.second_protocol && !document.getElementById('fcrSecondProtocol').value.trim()) {
      document.getElementById('fcrSecondProtocol').value = res.second_protocol;
    }
    if (res.second_channel) selectMatchingOption('fcrSecondChannel', res.second_channel);
    if (res.return_interval) selectMatchingOption('fcrInterval', res.return_interval);
    if (res.same_reason) document.getElementById('fcrSameReason').value = res.same_reason;
    if (res.resolved_second) selectMatchingOption('fcrResolvedSecond', res.resolved_second);
    if (res.fcr_root_cause && !document.getElementById('fcrRootCause').value.trim()) {
      document.getElementById('fcrRootCause').value = res.fcr_root_cause;
    }
    if (res.journey_summary && !document.getElementById('fcrJourneySummary').value.trim()) {
      document.getElementById('fcrJourneySummary').value = res.journey_summary;
    }
    saveDraft();
    showToast(`2º contato (rechamada) localizado automaticamente (${res.source} · Prot. ${res.second_protocol})!`);
  } catch (err) {
    if (!silent) showToast(`Erro na busca automática FCR: ${err.message}`);
  }
}

function applyAllAiMarks(silent = false) {
  if (!state.aiAssistEnabled) return;
  const analysis = state.aiAnalysis || {};
  const alerts = analysis.critical_alerts || [];
  const sugItems = analysis.suggested_items || [];
  const scId = state.selectedScorecard?.scorecard_id || 'SC-VOICE';
  const tax = getActiveTaxonomyForScorecard(scId);

  // 1) Mark each suggested scorecard item + fill its comment
  let markedCount = 0;
  for (const s of sugItems) {
    const target = state.itemAnswers[s.id];
    if (target) {
      if (s.answer === 'N/A') {
        target.answer = 'N/A';
      } else {
        target.answer = target.critical ? 'NCG' : (['Parcial', 'Não conforme'].includes(s.answer) ? s.answer : 'Não conforme');
      }
      if (s.comment) target.comment = s.comment;
      markedCount += 1;
    }
  }

  // 2) Fallback: ensure EVERY critical alert marks its matching NCG item + NCG selector; if 0 alerts, CLEAR stale manual NCG!
  const selNcg = document.getElementById('inputManualNcg');
  if (alerts.length) {
    const topAlert = alerts[0];
    const code = topAlert.ncg_code || 'NCG-07';
    if (selNcg && [...selNcg.options].some(o => o.value === code)) selNcg.value = code;

    for (const al of alerts) {
      const aCode = (al.ncg_code || '').toUpperCase();
      const critItem = Object.values(state.itemAnswers).find(it => it.critical && (it.ncg_code || '').toUpperCase() === aCode)
        || Object.values(state.itemAnswers).find(it => it.critical && it.answer === 'Conforme');
      if (critItem && critItem.answer !== 'NCG') {
        critItem.answer = 'NCG';
        critItem.comment = `${al.title}: ${al.evidence || ''}`.trim();
        markedCount += 1;
      }
    }

    // Smartly select the exact classification for this scorecard (Fraud vs Pillars vs Operational)
    const codes = alerts.map(a => (a.ncg_code || '').toUpperCase());
    if (tax.mode === 'fraud') {
      if (codes.includes('NCG-07')) {
        populatePrimaryClassificationOptions('Concessão de Vantagem Indevida (KB-FRD-01)', 'Religue de Confiança Fora da Regra (KB-022)');
      } else if (codes.includes('NCG-08')) {
        populatePrimaryClassificationOptions('Quebra de Segurança & Titularidade LGPD/PCI (KB-FRD-05)', 'Titularidade & Terceiro Sem CPF');
      } else if (codes.includes('NCG-03') || codes.includes('NCG-02') || codes.includes('NCG-01')) {
        populatePrimaryClassificationOptions('Fraude de Fila & Manipulação de KPIs (KB-FRD-03)', 'Manipulação de Pesquisa & Chamada');
      } else if (codes.includes('NCG-06')) {
        populatePrimaryClassificationOptions('Cramming & Fraude Comercial (KB-FRD-04)', 'Venda Sem Aceite & Churn Artificial');
      } else if (codes.includes('NCG-12') || codes.includes('NCG-11')) {
        populatePrimaryClassificationOptions('Conduta Crítica / Desrespeito Grave (KB-FRD-06)', 'Ofensa, Agressividade & Ironia');
      }
    } else if (tax.mode === 'pillars') {
      if (codes.includes('NCG-12') || codes.includes('NCG-11') || codes.includes('NCG-01') || codes.includes('NCG-02') || codes.includes('NCG-03')) {
        populatePrimaryClassificationOptions('Comportamento (Behavior)', codes.includes('NCG-12') || codes.includes('NCG-11') ? 'Postura & Conduta' : 'Transferência & Abandono');
      } else {
        populatePrimaryClassificationOptions('Conhecimento (Knowledge)', 'Falha de Regra / Informação');
      }
    } else if (tax.mode === 'operational') {
      populatePrimaryClassificationOptions('Erro Grave / Regulatório (NCG)', 'Violação Crítica');
    }
  } else {
    if (selNcg) selNcg.value = '';
    if (tax.mode === 'pillars' && analysis.suggested_pillar && CAUSE_TAXONOMY[analysis.suggested_pillar]) {
      populatePrimaryClassificationOptions(analysis.suggested_pillar);
    }
  }

  // 3) Auto-fill Cause Comment, Tabulation, CSAT & FULL Devolutiva (Strengths + Improvements + Agent Message)!
  if (analysis.suggested_cause_comment) document.getElementById('inputCauseComment').value = analysis.suggested_cause_comment;
  if (analysis.suggested_tabulation && ['Correta', 'Incorreta', 'Ausente'].includes(analysis.suggested_tabulation)) {
    document.getElementById('inputTabulation').value = analysis.suggested_tabulation;
  }
  if (analysis.suggested_csat_invited && ['Sim', 'Não'].includes(analysis.suggested_csat_invited)) {
    document.getElementById('inputCsatInvited').value = analysis.suggested_csat_invited;
  }
  if (analysis.suggested_strengths) document.getElementById('inputStrengths').value = analysis.suggested_strengths;
  if (analysis.suggested_improvements) document.getElementById('inputImprovements').value = analysis.suggested_improvements;
  if (analysis.suggested_agent_message) document.getElementById('inputAgentMessage').value = analysis.suggested_agent_message;

  renderScorecardSections();
  recalculateScore();
  saveDraft();
  if (!silent) {
    showToast(`${markedCount} item(ns), NCGs e devolutiva/recado preenchidos automaticamente pela IA! Revise livremente.`);
  } else if (markedCount > 0 || alerts.length > 0) {
    showToast(`IA marcou automaticamente ${markedCount} desvio(s)/NCG(s) e preencheu devolutiva e recado ao operador!`);
  }
}

function parseTranscriptTurns(rawText) {
  return (rawText || '').split('\n').map(l => l.trim()).filter(Boolean).map(line => {
    const m = line.match(/^(\[[^\]]+\])\s*([^:]+):\s*(.*)$/);
    return m ? { ts: m[1], speaker: m[2].trim(), text: m[3] } : { ts: '[00:00]', speaker: 'Cliente', text: line };
  });
}

function serializeTranscriptTurns(turns) {
  return turns.map(t => `${t.ts} ${t.speaker}: ${t.text}`).join('\n');
}

function toggleTranscriptEditMode() {
  state.transcriptEditMode = !state.transcriptEditMode;
  document.getElementById('transcriptEditTools').classList.toggle('hidden', !state.transcriptEditMode);
  document.getElementById('toggleEditTranscriptBtn').textContent = state.transcriptEditMode ? 'Concluir Edição' : 'Corrigir / Reportar Erro';
  renderTranscript('transcriptStream', state.uploadedMedia.transcript, 'all', state.transcriptEditMode);
}

function changeTurnSpeaker(idx, newSpeaker) {
  const turns = parseTranscriptTurns(state.uploadedMedia.transcript);
  if (!turns[idx]) return;
  turns[idx].speaker = newSpeaker;
  state.uploadedMedia.transcript = serializeTranscriptTurns(turns);
  renderTranscript('reviewTranscriptStream', state.uploadedMedia.transcript, 'all', true);
  renderTranscript('transcriptStream', state.uploadedMedia.transcript, 'all', state.transcriptEditMode);
  renderSilenceTelemetry('silenceTelemetryReview');
  renderSilenceTelemetry('silenceTelemetryStep4');
  saveDraft();
}

function updateTurnText(idx, newText) {
  const turns = parseTranscriptTurns(state.uploadedMedia.transcript);
  if (!turns[idx]) return;
  turns[idx].text = newText;
  state.uploadedMedia.transcript = serializeTranscriptTurns(turns);
  saveDraft();
}

function splitTurnSentence(idx) {
  const turns = parseTranscriptTurns(state.uploadedMedia.transcript);
  if (!turns[idx]) return;
  const cur = turns[idx];
  let part1 = '', part2 = '';
  if (cur.text.includes('|')) {
    const pos = cur.text.indexOf('|');
    part1 = cur.text.slice(0, pos).trim();
    part2 = cur.text.slice(pos + 1).trim();
  } else {
    const m = cur.text.match(/^(.+?[.?!])\s+(.+)$/);
    if (m) { part1 = m[1].trim(); part2 = m[2].trim(); }
    else {
      const mid = Math.floor(cur.text.length / 2);
      const sp = cur.text.indexOf(' ', mid);
      const cut = sp > 0 ? sp : mid;
      part1 = cur.text.slice(0, cut).trim();
      part2 = cur.text.slice(cut).trim();
    }
  }
  if (!part2) { showToast('Insira o símbolo "|" onde deseja separar a frase e clique em Dividir.'); return; }
  const nextSpeaker = cur.speaker === 'Operador' ? 'Cliente' : 'Operador';
  turns.splice(idx, 1, { ts: cur.ts, speaker: cur.speaker, text: part1 }, { ts: cur.ts, speaker: nextSpeaker, text: part2 });
  state.uploadedMedia.transcript = serializeTranscriptTurns(turns);
  renderTranscript('reviewTranscriptStream', state.uploadedMedia.transcript, 'all', true);
  renderTranscript('transcriptStream', state.uploadedMedia.transcript, 'all', state.transcriptEditMode);
  saveDraft();
  showToast('Frase separada em 2 falas! Ajuste os falantes e clique em Confirmar/Reanalisar.');
}

async function submitTranscriptCorrectionAndReanalyze() {
  const note = document.getElementById('sttIssueNote').value.trim();
  showToast('Enviando correção e reanalisando com a IA...');
  try {
    const res = await apiRequest('/api/media/reanalyze', {
      method: 'POST',
      body: JSON.stringify({
        transcript: state.uploadedMedia.transcript,
        issue_note: note || 'Correção manual de falante/frase pelo monitor',
        filename: state.uploadedMedia.filename,
        scorecard_items: getFlatScorecardItems(),
      }),
    });
    state.aiAnalysis = res.ai_analysis || { customer_name: '', detected_reason: '', critical_alerts: [], suggested_items: [] };
    const rm = res.resolved_metadata || {};
    if (rm.customer_id && !document.getElementById('inputCustomerId').value.trim()) document.getElementById('inputCustomerId').value = rm.customer_id;
    if (rm.customer_name && !document.getElementById('inputCustomerName').value.trim()) document.getElementById('inputCustomerName').value = rm.customer_name;
    if (rm.protocol && !document.getElementById('inputProtocol').value.trim()) document.getElementById('inputProtocol').value = rm.protocol;
    renderSilenceTelemetry('silenceTelemetryStep4', res.silence_metrics);
    renderCriticalAlertsBanner();
    // Reset previously auto-marked items and re-apply fresh AI evaluation onto the form!
    Object.values(state.itemAnswers).forEach(it => { it.answer = 'Conforme'; it.comment = ''; });
    document.getElementById('inputManualNcg').value = '';
    if (state.aiAnalysis.critical_alerts?.length || state.aiAnalysis.suggested_items?.length) {
      applyAllAiMarks();
    } else {
      renderScorecardSections();
      recalculateScore();
    }
    saveDraft();
    showToast(`Reanálise concluída e ficha atualizada! ${state.aiAnalysis.critical_alerts?.length ? `${state.aiAnalysis.critical_alerts.length} alerta(s) crítico(s) sinalizado(s).` : 'Transcrição validada.'}`);
  } catch (err) { showToast(err.message); }
}

function renderTranscript(containerId, rawText, filter, editable = false) {
  const el = document.getElementById(containerId);
  const turns = parseTranscriptTurns(rawText);
  if (!turns.length) {
    el.innerHTML = '<div style="text-align:center;padding:24px;color:var(--text-muted);font-size:12px">Nenhum arquivo anexado. Volte ao Passo 2 para anexar uma gravação (.wav) ou conversa (.txt/.json).</div>';
    return;
  }
  const html = turns.map((t, idx) => {
    const isSystem = t.speaker.toLowerCase().includes('sistema');
    const isAgent = t.speaker.toLowerCase().includes('operador') || t.speaker.toLowerCase().includes('caju');
    const isThird = t.speaker.toLowerCase().includes('terceiro');
    if (filter === 'speech' && isSystem) return '';
    if (filter === 'system' && !isSystem) return '';
    const cls = isSystem ? 'bubble-system' : (isAgent ? 'bubble-agent' : (isThird ? 'bubble-third' : 'bubble-customer'));
    if (editable && !isSystem) {
      return `<div class="bubble ${cls}" style="max-width:100%">
        <div style="display:flex;align-items:center;gap:6px;margin-bottom:4px">
          <input value="${escapeHtml(t.ts)}" oninput="updateTurnTimestamp(${idx}, this.value)" style="width:70px;padding:2px 6px;border:1px solid #C8D6D4;border-radius:6px;font-size:11px;font-weight:700">
          <small style="margin:0">${escapeHtml(t.speaker)}</small>
          <button type="button" class="btn btn-ghost btn-sm" style="margin-left:auto;padding:2px 6px;font-size:10px;color:var(--danger)" onclick="removeTranscriptTurn(${idx})">✕</button>
        </div>
        <input value="${escapeHtml(t.text)}" oninput="updateTurnText(${idx}, this.value)" style="width:100%;padding:5px 8px;border:1px solid #C8D6D4;border-radius:7px;font-size:12px;margin-top:2px">
        <div class="bubble-edit-bar">
          ${['Operador', 'Cliente', 'Terceiro'].map(sp => `<button type="button" class="btn btn-sm ${t.speaker === sp ? '' : 'btn-ghost'}" style="padding:3px 8px;font-size:10.5px" onclick="changeTurnSpeaker(${idx},'${sp}')">${sp}</button>`).join('')}
          <button type="button" class="btn btn-secondary btn-sm" style="padding:3px 8px;font-size:10.5px;margin-left:auto" onclick="splitTurnSentence(${idx})">✂ Dividir frase</button>
        </div>
      </div>`;
    }
    const sec = parseTimestampToSec(t.ts);
    const tsHtml = state.uploadedMedia.type === 'audio'
      ? `<span class="ts-link" onclick="seekAudioTo(${sec})" title="Ir para ${escapeHtml(t.ts)} no áudio">${escapeHtml(t.ts)}</span>`
      : escapeHtml(t.ts);
    return `<div class="bubble ${cls}" data-sec="${sec}"><small>${tsHtml} · ${escapeHtml(t.speaker)}</small>${escapeHtml(t.text)}</div>`;
  }).filter(Boolean).join('');
  el.innerHTML = html || '<div style="padding:14px;color:var(--text-muted);font-size:12px">Nenhum registro neste filtro.</div>';
}

function filterTranscript(mode) { renderTranscript('transcriptStream', state.uploadedMedia.transcript, mode, state.transcriptEditMode); }

function renderScorecardSections() {
  document.getElementById('sectionsContainer').innerHTML = state.selectedScorecard.sections.map((sec, sIdx) => {
    const secNum = sec.number || String(sIdx + 1);
    return `
    <div class="section-card ${sec.type === 'ncg' ? 'ncg' : ''}">
      <div class="section-head">
        <span>${escapeHtml(secNum)}. ${escapeHtml(sec.title)}</span>
        <span>${sec.type === 'ncg' ? 'Bloco eliminatório (NCG)' : 'Pontuação'}</span>
      </div>
      ${sec.items.map((item, iIdx) => {
        const itemCode = item.code || `${secNum}.${iIdx + 1}`;
        if (!state.itemAnswers[item.id]) {
          state.itemAnswers[item.id] = { id: item.id, code: itemCode, label: item.label, weight: item.weight, critical: Boolean(item.critical), ncg_code: item.ncg_code || '', answer: 'Conforme', comment: '' };
        } else {
          state.itemAnswers[item.id].code = itemCode;
        }
        const ans = state.itemAnswers[item.id];
        const choices = item.critical ? ['Conforme', 'NCG', 'N/A'] : ['Conforme', 'Parcial', 'Não conforme', 'N/A'];
        return `<div class="criterion-row">
          <div class="criterion-top">
            <div style="font-size:13px;font-weight:500"><span class="item-code-pill">${escapeHtml(itemCode)}</span>${escapeHtml(item.label)}</div>
            <span class="weight-badge ${item.critical ? 'critical' : ''}">${item.critical ? `Crítico · Zera (${escapeHtml(item.ncg_code || 'NCG')})` : `${item.weight} pts`}</span>
          </div>
          <div class="criterion-controls">
            <div class="option-group">
              ${choices.map(ch => {
                const cls = ans.answer === ch ? (ch === 'Conforme' ? 'is-ok' : (ch === 'Parcial' ? 'is-partial' : (ch === 'N/A' ? 'is-na' : 'is-fail'))) : '';
                return `<button type="button" class="choice-btn ${cls}" onclick="setCriterionAnswer('${item.id}','${ch}')">${ch === 'NCG' ? 'Não Conforme (Zera)' : ch}</button>`;
              }).join('')}
            </div>
            <button type="button" class="btn btn-ghost btn-sm" onclick="toggleCriterionNote('${item.id}')">
              <svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
              Comentário
            </button>
          </div>
          <div class="criterion-note ${ans.comment ? '' : 'hidden'}" id="noteBox_${item.id}">
            <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:5px">
              <span style="font-size:11px;font-weight:700;color:var(--text-muted)">Observação do avaliador no item ${escapeHtml(itemCode)}</span>
              <button type="button" class="btn btn-ai" onclick="improveFieldWithAI('noteInput_${item.id}','Comentário do item ${escapeHtml(itemCode)}')"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10.7l-5.2 2.4L12 19l-2.8-5.9L4 10.7l6.1-1.9Z"/></svg>Sugerir / Melhorar</button>
            </div>
            <textarea id="noteInput_${item.id}" rows="2" placeholder="Registre a evidência observada neste critério..." oninput="state.itemAnswers['${item.id}'].comment=this.value">${escapeHtml(ans.comment)}</textarea>
          </div>
        </div>`;
      }).join('')}
    </div>`;
  }).join('');
}

function setCriterionAnswer(id, answer) {
  state.itemAnswers[id].answer = answer;
  // If user clears a critical item back to Conforme or N/A and NO critical item remains NCG, auto-clear hidden #inputManualNcg so it NEVER secretly zeroes!
  if (state.itemAnswers[id].critical && answer !== 'NCG') {
    const anyOtherNcg = Object.values(state.itemAnswers).some(it => it.critical && it.answer === 'NCG');
    if (!anyOtherNcg) {
      const selNcg = document.getElementById('inputManualNcg');
      if (selNcg && selNcg.value) selNcg.value = '';
    }
  }
  renderScorecardSections();
  recalculateScore();
  saveDraft();
}

function toggleCriterionNote(id) { document.getElementById(`noteBox_${id}`).classList.toggle('hidden'); }

function recalculateScore() {
  const items = Object.values(state.itemAnswers);
  let maxPts = 0, earnedPts = 0, autoNcg = '';
  for (const it of items) {
    if (it.critical) {
      if (it.answer === 'NCG') autoNcg = it.ncg_code || 'NCG';
    } else if (it.answer !== 'N/A') {
      maxPts += Number(it.weight || 0);
      if (it.answer === 'Conforme') earnedPts += Number(it.weight || 0);
      else if (it.answer === 'Parcial') earnedPts += Number(it.weight || 0) * 0.5;
    }
  }
  const manualNcg = document.getElementById('inputManualNcg').value;
  const ncg = manualNcg || autoNcg;
  let score = maxPts > 0 ? Math.round((earnedPts / maxPts) * 100) : 100;
  const box = document.getElementById('scoreSummaryBox');

  // Honor user profile preference: "auto_zero_on_ncg" (true = always auto-zero; false = evaluator decides!)
  const autoZeroPref = state.user?.preferences?.auto_zero_on_ncg !== false;
  const choiceBar = document.getElementById('ncgZeroChoiceBar');
  const applyZeroChk = document.getElementById('overrideApplyZeroChk');
  let applyZero = Boolean(ncg);
  if (choiceBar) {
    const showChoice = Boolean(ncg) && !autoZeroPref;
    choiceBar.classList.toggle('hidden', !showChoice);
    if (showChoice && applyZeroChk) {
      applyZero = Boolean(applyZeroChk.checked);
    }
  }

  if (ncg && applyZero) {
    score = 0;
    box.classList.add('zeroed');
    const manualHint = manualNcg && !autoNcg ? ` · (NCG manual selecionada na seção Causa Raiz)` : '';
    document.getElementById('scoreStatusLabel').textContent = `Zeramento por item crítico (${ncg})${manualHint}`;
  } else if (ncg && !applyZero) {
    box.classList.remove('zeroed');
    document.getElementById('scoreStatusLabel').textContent = `NCG registrada (${ncg}) · Sem zeramento (opção do avaliador)`;
  } else {
    box.classList.remove('zeroed');
    document.getElementById('scoreStatusLabel').textContent = maxPts === 0
      ? 'Chamada improdutiva / N/A (Sem penalização ao operador)'
      : (score >= 85 ? 'Dentro da meta (Conforme)' : (score >= 70 ? 'Atenção · Orientação' : 'Abaixo da meta · Reciclagem'));
  }
  document.getElementById('scoreNumericValue').textContent = score;
  enforceRootCausePillarRule(score);
  return { final_score: score, is_zeroed_ncg: Boolean(ncg && applyZero), ncg_code: ncg };
}

async function toggleMicRecording() {
  const btn = document.getElementById('micRecordBtn');
  if (state.mediaRecorder && state.mediaRecorder.state === 'recording') {
    if (state.micTimer) { clearInterval(state.micTimer); state.micTimer = null; }
    state.mediaRecorder.stop();
    btn.classList.remove('btn-danger');
    btn.classList.add('btn-secondary');
    btn.innerHTML = '<svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/></svg> Gravar Áudio pelo Microfone (Teste STT Real)';
    return;
  }
  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    state.recordedChunks = [];
    const mr = new MediaRecorder(stream);
    state.mediaRecorder = mr;
    mr.ondataavailable = e => { if (e.data.size > 0) state.recordedChunks.push(e.data); };
    mr.onstop = async () => {
      stream.getTracks().forEach(t => t.stop());
      const blob = new Blob(state.recordedChunks, { type: 'audio/webm' });
      const file = new File([blob], `gravacao_microfone_${Date.now()}.webm`, { type: 'audio/webm' });
      await handleMediaUpload(file);
    };
    mr.start();
    state.micElapsedSec = 0;
    btn.classList.remove('btn-secondary');
    btn.classList.add('btn-danger');
    btn.textContent = 'Gravando 00:00 · Parar e Transcrever';
    state.micTimer = setInterval(() => {
      state.micElapsedSec += 1;
      btn.textContent = `Gravando ${formatDuration(state.micElapsedSec)} · Parar e Transcrever`;
    }, 1000);
    showToast('Gravando áudio do microfone com minutagem ao vivo... clique para parar e transcrever.');
  } catch (err) {
    showToast('Permissão de microfone negada ou microfone indisponível.');
  }
}

function renderCopilotThread() {
  const box = document.getElementById('copilotThread');
  if (!box) return;
  if (!state.copilotHistory.length) {
    box.innerHTML = '<div style="font-size:12px;color:var(--text-muted);text-align:center;padding:16px 8px">Faça perguntas em sequência sobre o contato anexado. O histórico fica mantido nesta monitoria.</div>';
    return;
  }
  box.innerHTML = state.copilotHistory.map(m => `
    <div class="cop-msg ${m.role === 'user' ? 'user' : 'assistant'}">
      ${escapeHtml(m.text)}
      ${m.meta ? `<small>${escapeHtml(m.meta)}</small>` : ''}
    </div>`).join('');
  box.scrollTop = box.scrollHeight;
}

function clearCopilotChat() {
  state.copilotHistory = [];
  renderCopilotThread();
  saveDraft();
}

async function askCopilot(presetQuestion) {
  const inp = document.getElementById('copilotQuestion');
  const q = presetQuestion || inp.value.trim();
  if (!q) return;
  inp.value = '';
  const historyToSend = state.copilotHistory.map(m => ({ role: m.role, text: m.text }));
  state.copilotHistory.push({ role: 'user', text: q });
  state.copilotHistory.push({ role: 'assistant', text: 'Consultando IA real + RAG da Base de Conhecimento Cajuí...', pending: true });
  renderCopilotThread();
  try {
    const res = await apiRequest('/api/copilot', {
      method: 'POST',
      body: JSON.stringify({
        mode: 'ask',
        question: q,
        transcript: state.uploadedMedia.transcript,
        history: historyToSend,
        scorecard_items: getFlatScorecardItems(),
      }),
    });
    state.copilotHistory.pop();
    state.copilotHistory.push({
      role: 'assistant',
      text: res.answer,
      meta: `Motor: ${(res.provider || '').toUpperCase()} (${res.model || ''}) · ${res.latency_ms || 0} ms · RAG KB Cajuí`,
    });
    renderCopilotThread();
    saveDraft();
  } catch (err) {
    state.copilotHistory.pop();
    state.copilotHistory.push({ role: 'assistant', text: `Atenção: ${err.message}` });
    renderCopilotThread();
  }
}

async function improveFieldWithAI(inputId, fieldName) {
  const el = document.getElementById(inputId);
  if (!el) return;
  showToast('Reescrevendo com IA generativa (RAG KB Cajuí)...');
  try {
    const res = await apiRequest('/api/copilot', {
      method: 'POST',
      body: JSON.stringify({ mode: 'improve_field', field_name: fieldName, current_text: el.value, transcript: state.uploadedMedia.transcript }),
    });
    el.value = res.answer;
    el.dispatchEvent(new Event('input'));
    showToast(`Texto reescrito por ${(res.provider || 'IA').toUpperCase()} em ${res.latency_ms || 0} ms!`);
  } catch (err) { showToast(err.message); }
}

async function submitEvaluation(continueSameScorecard = false, bypassZeroConfirm = false) {
  const calc = recalculateScore();
  const usedScorecardId = state.selectedScorecard.scorecard_id;

  // 1. Mandatory Audio Listening Gate (must listen at least 1x, allowed at 1.0x / 1.25x / 1.5x / 2.0x)
  if (state.uploadedMedia.type === 'audio' && state.uploadedMedia.url && !state.audioListenedComplete && !state.editingId) {
    showToast('Obrigatório ouvir a gravação ao menos 1x antes de finalizar (você pode usar velocidade 1.25x, 1.5x ou 2.0x).');
    document.getElementById('audioPlayerContainer')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
    return;
  }

  // 2. Mandatory Fields Validation
  const missing = [];
  if (!document.getElementById('inputEmployeeId').value.trim()) missing.push('Matrícula do Operador');
  if (!document.getElementById('inputAgentName').value.trim()) missing.push('Nome do Operador');
  if (!document.getElementById('inputProtocol').value.trim()) missing.push('Protocolo do Contato');
  if (!document.getElementById('inputContactDate').value) missing.push('Data do Contato');
  if (usedScorecardId === 'SC-FCR24') {
    if (!document.getElementById('fcrSecondProtocol').value.trim()) missing.push('Protocolo do 2º Atendimento / Rechamada (FCR)');
    if (!document.getElementById('fcrRootCause').value.trim()) missing.push('Causa Raiz da Rechamada (FCR)');
  }
  if (calc.final_score < 100 && !document.getElementById('inputImprovements').value.trim()) {
    missing.push('Oportunidades de Melhoria (obrigatório quando nota < 100)');
  }
  const isExceptional = EXCEPTIONAL_SCORECARDS.includes(usedScorecardId);
  const strictlyRequiresPillar = !isExceptional && PILLAR_SCORECARDS.includes(usedScorecardId);
  if (strictlyRequiresPillar && (document.getElementById('inputPillar').value || '').toLowerCase().startsWith('sem ')) {
    missing.push('Pilar de Responsabilidade (obrigatório em FCR/CSAT/Transferência)');
  }
  if (missing.length) {
    showToast(`Preencha os campos obrigatórios: ${missing.join(' · ')}`);
    return;
  }

  // 3. Anti-Forgetting Zeroing Confirmation Gate
  const aiAlerts = (state.aiAnalysis && state.aiAnalysis.critical_alerts) || [];
  const hasCriticalIndication = aiAlerts.length > 0 || ((state.aiAnalysis && state.aiAnalysis.suggested_items) || []).some(s => s.answer === 'NCG');
  if (!bypassZeroConfirm && hasCriticalIndication && !calc.is_zeroed_ncg && calc.final_score > 0) {
    const alertSummary = aiAlerts.map(a => `• ${a.ncg_code || 'NCG'}: ${a.title} ("${(a.evidence || '').slice(0, 90)}")`).join('\n');
    const proceed = window.confirm(
      `ATENÇÃO · POSSÍVEL ZERAMENTO (NCG) NÃO MARCADO!\n\n` +
      `A IA detectou indício de falha grave neste atendimento:\n${alertSummary || '• Item crítico sinalizado na análise.'}\n\n` +
      `Porém a ficha está sendo finalizada COM NOTA (${calc.final_score} pts) e SEM zeramento.\n\n` +
      `Clique em CANCELAR para revisar/zerar a ficha, ou OK se você tem CERTEZA que deseja finalizar sem zerar.`
    );
    if (!proceed) {
      document.getElementById('aiCriticalAlertsBanner')?.scrollIntoView({ behavior: 'smooth', block: 'center' });
      return;
    }
  }

  const payload = {
    scorecard_id: usedScorecardId,
    scorecard_name: state.selectedScorecard.name,
    agent_employee_id: document.getElementById('inputEmployeeId').value.trim(),
    agent_name: document.getElementById('inputAgentName').value.trim(),
    agent_email: document.getElementById('inputAgentEmail').value.trim(),
    supervisor_name: document.getElementById('inputSupervisor').value.trim(),
    channel: document.getElementById('inputChannel').value,
    product: document.getElementById('inputProduct').value,
    customer_id: document.getElementById('inputCustomerId').value.trim(),
    customer_name: document.getElementById('inputCustomerName').value.trim(),
    protocol: document.getElementById('inputProtocol').value.trim(),
    contact_date: document.getElementById('inputContactDate').value,
    contact_time: document.getElementById('inputContactTime').value,
    media_url: state.uploadedMedia.url,
    media_type: state.uploadedMedia.type,
    transcript: state.uploadedMedia.transcript,
    audit_duration_sec: state.stopwatchSec,
    final_score: calc.final_score,
    is_zeroed_ncg: calc.is_zeroed_ncg,
    ncg_code: calc.ncg_code,
    root_cause_pillar: document.getElementById('inputPillar').value,
    cause_reason: document.getElementById('inputCauseReason').value,
    cause_subreason: document.getElementById('inputCauseSubreason').value,
    cause_comment: document.getElementById('inputCauseComment').value.trim(),
    tabulation_status: document.getElementById('inputTabulation').value,
    tier1_scope: document.getElementById('inputTier1Scope').value,
    involved_department: document.getElementById('inputDepartment').value,
    csat_invited: document.getElementById('inputCsatInvited').value,
    is_confidential: Boolean(document.getElementById('inputIsConfidential')?.checked),
    is_above_target: Boolean(state.isAboveTarget || usedScorecardId === 'SC-EXCEPTIONAL'),
    agent_kpis_snapshot: state.currentAgentKpis || {},
    fcr_details: usedScorecardId === 'SC-FCR24' ? {
      first_protocol: document.getElementById('fcrFirstProtocol')?.value.trim() || '',
      second_protocol: document.getElementById('fcrSecondProtocol')?.value.trim() || '',
      fcr_quartile: document.getElementById('fcrQuartile')?.value || 'Q2',
      return_interval: document.getElementById('fcrInterval')?.value || '',
      same_reason: document.getElementById('fcrSameReason')?.value || 'Sim',
      resolved_second: document.getElementById('fcrResolvedSecond')?.value || 'Sim',
      second_channel: document.getElementById('fcrSecondChannel')?.value || '',
      fcr_root_cause: document.getElementById('fcrRootCause')?.value.trim() || '',
      journey_summary: document.getElementById('fcrJourneySummary')?.value.trim() || '',
    } : {},
    items: Object.values(state.itemAnswers),
    strengths: document.getElementById('inputStrengths').value.trim(),
    improvements: document.getElementById('inputImprovements').value.trim(),
    agent_message: document.getElementById('inputAgentMessage').value.trim(),
  };

  try {
    if (state.editingId) {
      await apiRequest(`/api/evaluations/${state.editingId}`, { method: 'PUT', body: JSON.stringify(payload) });
      state.lastSavedEvalId = state.editingId;
      playNotificationBeep('eval_submitted');
      showToast(`Monitoria ${state.editingId} atualizada com sucesso!`);
    } else {
      const res = await apiRequest('/api/evaluations', { method: 'POST', body: JSON.stringify(payload) });
      state.lastSavedEvalId = res.evaluation_id;
      clearDraft();
      playNotificationBeep('eval_submitted');
      showToast(`Monitoria ${res.evaluation_id} registrada! Já disponível para o agente.`);
    }
    state.lastUsedScorecardId = usedScorecardId;
    state.editingId = null;
    stopStopwatch();
    await fetchEvaluations();
    if (hasPermission('create_evaluation')) {
      try { const agRes = await apiRequest('/api/agents'); state.agents = agRes.agents || []; } catch (e) {}
    }
    renderSidebar();
    if (continueSameScorecard) {
      resetNewEvaluationWizard();
      selectScorecard(usedScorecardId);
      showToast('Monitoria salva! Pronta para avaliar o próximo contato na mesma ficha.');
    } else {
      navigateTo('evaluations');
    }
  } catch (err) { showToast(err.message); }
}

function startAnotherOnSameScorecard() {
  const scId = state.lastUsedScorecardId;
  state.lastSavedEvalId = '';
  clearDraft();
  resetNewEvaluationWizard();
  navigateTo('new-evaluation');
  if (scId) selectScorecard(scId);
}

function cancelEvaluation() { state.editingId = null; stopStopwatch(); navigateTo('evaluations'); }

/* ==================== EVALUATIONS LIST ==================== */
function renderEvaluationsView() {
  const sameSc = state.scorecards.find(s => s.scorecard_id === state.lastUsedScorecardId);
  const savedBanner = state.lastSavedEvalId && hasPermission('create_evaluation')
    ? `<div class="card" style="padding:14px 18px;background:var(--success-bg);border-color:var(--success);display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap">
        <span style="font-size:13px;font-weight:700;color:var(--success)">Monitoria ${escapeHtml(state.lastSavedEvalId)} registrada com sucesso!</span>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          ${sameSc ? `<button class="btn btn-sm" onclick="startAnotherOnSameScorecard()">+ Nova na mesma ficha (${escapeHtml(sameSc.name)})</button>` : ''}
          <button class="btn btn-secondary btn-sm" onclick="state.lastSavedEvalId=''; clearDraft(); resetNewEvaluationWizard(); navigateTo('new-evaluation')">Escolher outra ficha</button>
          <button class="btn btn-ghost btn-sm" onclick="exportEvaluationPdf('${escapeHtml(state.lastSavedEvalId)}')">Baixar PDF</button>
        </div>
      </div>`
    : '';
  document.getElementById('view-evaluations').innerHTML = `
    ${savedBanner}
    <div class="card">
      <div class="card-header">
        <h2>${state.user.role === 'agent' ? 'Minhas Monitorias' : 'Monitorias Realizadas'} (${state.evaluations.length})</h2>
        <div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center">
          <select id="filterChannel" onchange="applyEvaluationFilters()" style="padding:7px 10px;border:1px solid var(--border);border-radius:8px;font-size:12px">
            <option value="">Todos os canais</option><option value="Voz">Voz (Genesys)</option><option value="WhatsApp">WhatsApp</option><option value="Chat (site e app)">Chat Site/App</option><option value="Bot Caju">Bot Caju</option><option value="Tela (Genesys/IXC)">Tela Sigilosa</option>
          </select>
          <select id="filterStatus" onchange="applyEvaluationFilters()" style="padding:7px 10px;border:1px solid var(--border);border-radius:8px;font-size:12px">
            <option value="">Todos os status</option>
            <option>Aguardando ciência do agente</option>
            <option>Sigilosa · Restrita QA/Compliance</option>
            <option>Aprovada pelo agente</option>
            <option>Em contestação</option>
            <option>Fechada pelo supervisor</option>
            <option>Contestação Procedente</option>
            <option>Contestação Improcedente</option>
          </select>
          ${hasPermission('export_csv') ? `<button class="btn btn-secondary btn-sm" onclick="downloadCsvExport()"><svg class="icon icon-sm" viewBox="0 0 24 24"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><polyline points="7 10 12 15 17 10"/><line x1="12" y1="15" x2="12" y2="3"/></svg>Exportar CSV</button>` : ''}
        </div>
      </div>
      <div id="evaluationsTableContainer">${buildEvaluationsTableHtml(state.evaluations, true)}</div>
    </div>`;
}

function applyEvaluationFilters() {
  const ch = document.getElementById('filterChannel').value;
  const st = document.getElementById('filterStatus').value;
  const filtered = state.evaluations.filter(e => (!ch || e.channel === ch) && (!st || e.workflow_status === st));
  document.getElementById('evaluationsTableContainer').innerHTML = buildEvaluationsTableHtml(filtered, true);
}

function buildEvaluationsTableHtml(list, paginate = false) {
  if (!list.length) return '<div style="padding:26px;text-align:center;color:var(--text-muted)">Nenhuma monitoria encontrada neste filtro.</div>';
  const canDelete = hasPermission('delete_evaluation');
  const pageSize = Math.max(5, Number(state.settings?.page_size || 20));
  const totalPages = Math.max(1, Math.ceil(list.length / pageSize));
  const page = Math.min(totalPages, Math.max(1, state.evalPage || 1));
  const visible = paginate ? list.slice((page - 1) * pageSize, page * pageSize) : list;
  const pagerHtml = (paginate && totalPages > 1)
    ? `<div style="display:flex;justify-content:space-between;align-items:center;padding:12px 4px 0;font-size:12px;color:var(--text-muted)">
        <span>Mostrando ${(page - 1) * pageSize + 1}–${Math.min(page * pageSize, list.length)} de ${list.length} monitorias (${pageSize}/página · ajustável em Configurações)</span>
        <div style="display:flex;gap:6px">
          <button class="btn btn-ghost btn-sm" ${page <= 1 ? 'disabled' : ''} onclick="state.evalPage=${page - 1};applyEvaluationFilters()">← Anterior</button>
          <span class="badge">Página ${page} / ${totalPages}</span>
          <button class="btn btn-ghost btn-sm" ${page >= totalPages ? 'disabled' : ''} onclick="state.evalPage=${page + 1};applyEvaluationFilters()">Próxima →</button>
        </div>
      </div>`
    : '';
  return `<div style="overflow-x:auto"><table>
    <thead><tr><th>ID / Data</th><th>Ficha &amp; Canal</th><th>Operador</th><th>Avaliador</th><th>Nota</th><th>Status</th><th style="text-align:right">Ações</th></tr></thead>
    <tbody>
      ${visible.map(e => {
        const canEdit = hasPermission('edit_any_evaluation') || (hasPermission('edit_own_evaluation') && e.evaluator_username === state.user.username);
        const stCls = e.workflow_status.includes('Aprovada') || e.workflow_status.includes('Fechada') || e.workflow_status.includes('Procedente') ? 'badge-success' : (e.workflow_status.includes('contestação') ? 'badge-danger' : 'badge-warning');
        return `<tr>
          <td><b>${escapeHtml(e.evaluation_id)}</b><br><small style="color:var(--text-muted)">${escapeHtml(e.contact_date)} ${escapeHtml(e.contact_time)}</small></td>
          <td>${escapeHtml(e.scorecard_name)}<br><span class="badge ${e.channel === 'Voz' ? 'badge-voice' : 'badge-chat'}">${getChannelIconSvg(e.channel)} ${escapeHtml(e.channel)}</span> <small style="color:var(--text-muted)">${escapeHtml(e.product)}</small></td>
          <td><b>${escapeHtml(e.agent_name)}</b><br><small style="color:var(--text-muted)">Mat. ${escapeHtml(e.agent_employee_id)}</small></td>
          <td>${escapeHtml(e.evaluator_name)}<br><small style="color:var(--text-muted)">${ROLE_LABELS[e.evaluator_role] || e.evaluator_role}</small></td>
          <td><span class="badge ${e.final_score >= 85 ? 'badge-success' : (e.final_score === 0 ? 'badge-danger' : 'badge-warning')}">${e.final_score}</span>${e.is_above_target ? '<br><span class="badge badge-gold" style="margin-top:3px">★ Acima da Meta</span>' : ''}</td>
          <td><span class="badge ${stCls}">${escapeHtml(e.workflow_status)}</span></td>
          <td style="text-align:right;white-space:nowrap">
            <button class="btn btn-secondary btn-sm" onclick="openEvaluationDetail('${escapeHtml(e.evaluation_id)}')">Abrir Ficha</button>
            <button class="btn btn-ghost btn-sm" onclick="exportEvaluationPdf('${escapeHtml(e.evaluation_id)}')">PDF</button>
            ${canEdit ? `<button class="btn btn-ghost btn-sm" onclick="startEditEvaluation('${escapeHtml(e.evaluation_id)}')">Editar</button>` : ''}
            ${canDelete ? `<button class="btn btn-danger btn-sm" onclick="deleteEvaluation('${escapeHtml(e.evaluation_id)}')">Excluir</button>` : ''}
          </td>
        </tr>`;
      }).join('')}
    </tbody>
  </table></div>${pagerHtml}`;
}

async function downloadCsvExport() {
  try {
    const r = await fetch('/api/evaluations/export', { headers: { 'X-Session-Token': state.token } });
    if (!r.ok) throw new Error('Sem permissão para exportar.');
    const blob = await r.blob();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'cajui_qa_evaluations.csv';
    a.click();
    showToast('CSV exportado com sucesso!');
  } catch (err) { showToast(err.message); }
}

async function deleteEvaluation(evalId) {
  if (!confirm(`Confirmar a exclusão definitiva da monitoria ${evalId}?`)) return;
  try {
    await apiRequest(`/api/evaluations/${evalId}`, { method: 'DELETE' });
    showToast(`Monitoria ${evalId} excluída.`);
    await fetchEvaluations();
    if (hasPermission('create_evaluation')) {
      try { const agRes = await apiRequest('/api/agents'); state.agents = agRes.agents || []; } catch (e) {}
    }
    renderSidebar();
    renderEvaluationsView();
  } catch (err) { showToast(err.message); }
}

function startEditEvaluation(evalId) {
  const ev = state.evaluations.find(x => x.evaluation_id === evalId);
  if (!ev) return;
  state.editingId = ev.evaluation_id;
  state.selectedScorecard = state.scorecards.find(s => s.scorecard_id === ev.scorecard_id) || state.scorecards[0];
  state.uploadedMedia = { url: ev.media_url || '', filename: (ev.media_url || '').split('/').pop(), type: ev.media_type || '', transcript: ev.transcript || '' };
  state.itemAnswers = {};
  (ev.items || []).forEach(it => { state.itemAnswers[it.id] = Object.assign({}, it); });
  state.stopwatchSec = Number(ev.audit_duration_sec || 0);
  state.isAboveTarget = Boolean(ev.is_above_target);
  updateAboveTargetButtonUi();

  navigateTo('new-evaluation');
  document.getElementById('inputEmployeeId').value = ev.agent_employee_id;
  document.getElementById('inputAgentName').value = ev.agent_name;
  document.getElementById('inputAgentEmail').value = ev.agent_email || '';
  document.getElementById('inputSupervisor').value = ev.supervisor_name;
  document.getElementById('inputChannel').value = ev.channel;
  document.getElementById('inputProduct').value = ev.product;
  document.getElementById('inputCustomerId').value = ev.customer_id;
  document.getElementById('inputCustomerName').value = ev.customer_name;
  document.getElementById('inputProtocol').value = ev.protocol;
  document.getElementById('inputContactDate').value = ev.contact_date;
  document.getElementById('inputContactTime').value = ev.contact_time;
  populatePrimaryClassificationOptions(ev.root_cause_pillar || '', ev.cause_reason || '', ev.cause_subreason || '');
  document.getElementById('inputCauseComment').value = ev.cause_comment || '';
  document.getElementById('inputTabulation').value = ev.tabulation_status || 'Correta';
  document.getElementById('inputTier1Scope').value = ev.tier1_scope || 'Sim';
  document.getElementById('inputDepartment').value = ev.involved_department || 'Só do Operador';
  document.getElementById('inputCsatInvited').value = ev.csat_invited || 'Sim';
  document.getElementById('inputManualNcg').value = ev.ncg_code || '';
  document.getElementById('inputStrengths').value = ev.strengths || '';
  document.getElementById('inputImprovements').value = ev.improvements || '';
  document.getElementById('inputAgentMessage').value = ev.agent_message || '';
  document.getElementById('saveEvaluationBtn').innerHTML = '<svg class="icon icon-sm" viewBox="0 0 24 24"><polyline points="20 6 9 17 4 12"/></svg> Salvar Alterações';
  openEvaluationWorkspace();
}

/* ==================== SCORECARDS BUILDER (ANALYST / COORDINATOR) ==================== */
let scEditorDraft = null;

async function refreshScorecardsList() {
  const res = await apiRequest('/api/scorecards');
  state.scorecards = res.scorecards || [];
}

async function renderScorecardsManagerView() {
  await refreshScorecardsList();
  document.getElementById('view-scorecards').innerHTML = `
    <div class="card">
      <div class="card-header">
        <div>
          <h2>Fichas de Monitoria Ativas (${state.scorecards.length})</h2>
          <span style="font-size:12px;color:var(--text-muted)">Crie novas fichas, edite critérios, pesos, blocos NCG e o Bloco Jeito Cajuí diretamente pelo portal.</span>
        </div>
        <button class="btn" onclick="openScorecardEditor(null)">+ Criar Nova Ficha</button>
      </div>
      <div style="overflow-x:auto"><table>
        <thead><tr><th>Código</th><th>Ficha &amp; Tipo</th><th>Canal Padrão</th><th>Blocos / Itens</th><th>Pontuação</th><th style="text-align:right">Ações</th></tr></thead>
        <tbody>
          ${state.scorecards.map(sc => {
            const totalItems = (sc.sections || []).reduce((a, s) => a + (s.items || []).length, 0);
            const totalPts = (sc.sections || []).filter(s => s.type !== 'ncg').reduce((a, s) => a + (s.items || []).reduce((x, i) => x + Number(i.weight || 0), 0), 0);
            return `<tr>
              <td><b>${escapeHtml(sc.scorecard_id)}</b></td>
              <td><b>${escapeHtml(sc.name)}</b><br><span class="type-badge">${escapeHtml(sc.scorecard_type || 'Qualidade QA')}</span></td>
              <td><span class="badge ${sc.default_channel === 'Voz' ? 'badge-voice' : 'badge-chat'}">${getChannelIconSvg(sc.default_channel)} ${escapeHtml(sc.default_channel)}</span></td>
              <td>${(sc.sections || []).length} blocos · ${totalItems} itens</td>
              <td><span class="badge ${totalPts === 100 ? 'badge-success' : 'badge-warning'}">${totalPts} pts</span></td>
              <td style="text-align:right;white-space:nowrap">
                <button class="btn btn-secondary btn-sm" onclick="openScorecardEditor('${escapeHtml(sc.scorecard_id)}')">Editar</button>
                <button class="btn btn-ghost btn-sm" onclick="duplicateScorecard('${escapeHtml(sc.scorecard_id)}')">Duplicar</button>
                <button class="btn btn-danger btn-sm" onclick="deactivateScorecard('${escapeHtml(sc.scorecard_id)}')">Desativar</button>
              </td>
            </tr>`;
          }).join('')}
        </tbody>
      </table></div>
    </div>`;
}

function openScorecardEditor(scorecardId) {
  if (scorecardId) {
    const sc = state.scorecards.find(s => s.scorecard_id === scorecardId);
    if (!sc) return;
    scEditorDraft = JSON.parse(JSON.stringify(sc));
    scEditorDraft._isNew = false;
  } else {
    scEditorDraft = {
      _isNew: true,
      scorecard_id: `SC-CUSTOM-${Math.floor(10 + Math.random() * 89)}`,
      name: '',
      scorecard_type: 'Personalizada · QA',
      default_channel: 'Voz',
      description: '',
      sections: [
        {
          id: 'regulatory', title: 'Conformidade Regulatória (Obrigatório · Zera)', type: 'ncg',
          items: [{ id: 'reg_lgpd', label: 'Confirmou titularidade de forma ativa conforme LGPD?', weight: 0, critical: true, ncg_code: 'NCG-08' }],
        },
        {
          id: 'jeito_cajui', title: 'Bloco Jeito Cajuí de Atender', type: 'points',
          items: [{ id: 'jc_tone', label: 'Conduziu o atendimento com acolhimento, ritmo humano e clareza no Jeito Cajuí?', weight: 25, critical: false, ncg_code: '' }],
        },
        {
          id: 'execution', title: 'Diagnóstico, Processo & Resolutividade', type: 'points',
          items: [{ id: 'exec_main', label: 'Seguiu o fluxo oficial da KB, validou a solução e convidou para CSAT (1 a 5)?', weight: 75, critical: false, ncg_code: '' }],
        },
      ],
    };
  }
  renderScorecardEditorModal();
  document.getElementById('detailModal').classList.remove('hidden');
}

function duplicateScorecard(scorecardId) {
  const sc = state.scorecards.find(s => s.scorecard_id === scorecardId);
  if (!sc) return;
  scEditorDraft = JSON.parse(JSON.stringify(sc));
  scEditorDraft._isNew = true;
  scEditorDraft.scorecard_id = `${sc.scorecard_id}-V2`;
  scEditorDraft.name = `${sc.name} (Cópia)`;
  renderScorecardEditorModal();
  document.getElementById('detailModal').classList.remove('hidden');
}

function renderScorecardEditorModal() {
  const d = scEditorDraft;
  const totalPts = d.sections.filter(s => s.type !== 'ncg').reduce((a, s) => a + s.items.reduce((x, i) => x + Number(i.weight || 0), 0), 0);
  const channels = ['Voz', 'WhatsApp', 'Chat (site e app)', 'E-mail', 'Público', 'Órgãos', 'Bot Caju', 'Tela (Genesys/IXC)'];
  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid var(--border);padding-bottom:12px;margin-bottom:14px">
      <div>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:18px;color:var(--sidebar-bg)">${d._isNew ? 'Criar Nova Ficha de Monitoria' : `Editar Ficha · ${escapeHtml(d.scorecard_id)}`}</h2>
        <span class="badge ${totalPts === 100 ? 'badge-success' : 'badge-warning'}" style="margin-top:4px">Soma dos pesos: ${totalPts} / 100 pts</span>
      </div>
      <div style="display:flex;gap:8px">
        <button class="btn" onclick="saveScorecardFromEditor()">Salvar Ficha</button>
        <button class="btn btn-ghost" onclick="closeModal()">Fechar</button>
      </div>
    </div>

    <div class="grid-3">
      <div class="field"><label>Código da Ficha</label><input value="${escapeHtml(d.scorecard_id)}" ${d._isNew ? '' : 'readonly style="background:#F7FAF9"'} oninput="scEditorDraft.scorecard_id=this.value"></div>
      <div class="field" style="grid-column:span 2"><label>Nome da Ficha</label><input value="${escapeHtml(d.name)}" placeholder="Ex.: Monitoria de Retenção Ativa" oninput="scEditorDraft.name=this.value"></div>
      <div class="field"><label>Canal Padrão</label><select onchange="scEditorDraft.default_channel=this.value">${channels.map(c => `<option ${c === d.default_channel ? 'selected' : ''}>${escapeHtml(c)}</option>`).join('')}</select></div>
      <div class="field" style="grid-column:span 2"><label>Tipo de Ficha (Badge)</label><input value="${escapeHtml(d.scorecard_type || '')}" placeholder="Ex.: VOC · Canais Críticos L3" oninput="scEditorDraft.scorecard_type=this.value"></div>
      <div class="field" style="grid-column:1/-1"><label>Descrição / Objetivo</label><input value="${escapeHtml(d.description || '')}" placeholder="Resumo dos critérios e benchmarks desta ficha..." oninput="scEditorDraft.description=this.value"></div>
    </div>

    <div style="display:flex;justify-content:space-between;align-items:center;margin:10px 0">
      <strong style="font-size:13px;color:var(--sidebar-bg)">Blocos &amp; Critérios Numerados (${d.sections.length} blocos)</strong>
      <div style="display:flex;gap:6px">
        <button type="button" class="btn btn-secondary btn-sm" onclick="addEditorSection('points')">+ Bloco Pontuação</button>
        <button type="button" class="btn btn-danger btn-sm" onclick="addEditorSection('ncg')">+ Bloco Crítico (NCG)</button>
      </div>
    </div>

    ${d.sections.map((sec, sIdx) => `
      <div class="section-card ${sec.type === 'ncg' ? 'ncg' : ''}" style="margin-bottom:12px">
        <div class="section-head" style="gap:8px;flex-wrap:wrap">
          <div style="display:flex;align-items:center;gap:8px;flex:1">
            <span>${sIdx + 1}.</span>
            <input value="${escapeHtml(sec.title)}" oninput="scEditorDraft.sections[${sIdx}].title=this.value" style="flex:1;padding:4px 8px;border:1px solid var(--border);border-radius:7px;font-size:12px;font-weight:700">
          </div>
          <div style="display:flex;gap:6px">
            <button type="button" class="btn btn-secondary btn-sm" onclick="addEditorItem(${sIdx})">+ Critério</button>
            <button type="button" class="btn btn-danger btn-sm" onclick="removeEditorSection(${sIdx})">Remover Bloco</button>
          </div>
        </div>
        ${sec.items.map((it, iIdx) => `
          <div style="padding:10px 14px;border-bottom:1px solid var(--border);display:grid;grid-template-columns:52px 1fr ${sec.type === 'ncg' ? '110px' : '82px'} 34px;gap:8px;align-items:center">
            <span class="item-code-pill" style="margin:0;text-align:center">${sIdx + 1}.${iIdx + 1}</span>
            <input value="${escapeHtml(it.label)}" oninput="scEditorDraft.sections[${sIdx}].items[${iIdx}].label=this.value" style="padding:6px 8px;border:1px solid var(--border);border-radius:7px;font-size:12px">
            ${sec.type === 'ncg'
              ? `<input value="${escapeHtml(it.ncg_code || 'NCG-08')}" placeholder="NCG-08" oninput="scEditorDraft.sections[${sIdx}].items[${iIdx}].ncg_code=this.value" style="padding:6px 8px;border:1px solid #E8B4B4;border-radius:7px;font-size:12px;font-weight:700">`
              : `<input type="number" min="0" max="100" value="${Number(it.weight || 0)}" onchange="scEditorDraft.sections[${sIdx}].items[${iIdx}].weight=Number(this.value);renderScorecardEditorModal()" style="padding:6px 8px;border:1px solid var(--border);border-radius:7px;font-size:12px;font-weight:700">`}
            <button type="button" class="btn btn-ghost btn-sm" style="padding:5px;color:var(--danger)" onclick="removeEditorItem(${sIdx},${iIdx})">✕</button>
          </div>
        `).join('')}
      </div>
    `).join('')}`;
}

function addEditorSection(type) {
  scEditorDraft.sections.push({
    id: `sec_${Date.now()}`,
    title: type === 'ncg' ? 'Novo Bloco Crítico (NCG)' : 'Novo Bloco de Avaliação',
    type,
    items: [{ id: `it_${Date.now()}`, label: 'Descreva o critério avaliado...', weight: type === 'ncg' ? 0 : 10, critical: type === 'ncg', ncg_code: type === 'ncg' ? 'NCG-08' : '' }],
  });
  renderScorecardEditorModal();
}

function removeEditorSection(sIdx) {
  scEditorDraft.sections.splice(sIdx, 1);
  renderScorecardEditorModal();
}

function addEditorItem(sIdx) {
  const sec = scEditorDraft.sections[sIdx];
  const isNcg = sec.type === 'ncg';
  sec.items.push({ id: `it_${Date.now()}_${Math.floor(Math.random() * 999)}`, label: 'Novo critério de avaliação...', weight: isNcg ? 0 : 10, critical: isNcg, ncg_code: isNcg ? 'NCG-08' : '' });
  renderScorecardEditorModal();
}

function removeEditorItem(sIdx, iIdx) {
  scEditorDraft.sections[sIdx].items.splice(iIdx, 1);
  renderScorecardEditorModal();
}

async function saveScorecardFromEditor() {
  const d = scEditorDraft;
  if (!d.name.trim()) { showToast('Informe o nome da ficha.'); return; }
  const totalPts = d.sections.filter(s => s.type !== 'ncg').reduce((a, s) => a + s.items.reduce((x, i) => x + Number(i.weight || 0), 0), 0);
  if (totalPts !== 100 && !window.confirm(`A soma dos pesos dos itens pontuados está em ${totalPts} pts (o padrão é 100 pts). Deseja salvar mesmo assim?`)) {
    return;
  }
  try {
    if (d._isNew) {
      await apiRequest('/api/scorecards', { method: 'POST', body: JSON.stringify(d) });
      showToast(`Ficha "${d.name}" criada com sucesso!`);
    } else {
      await apiRequest(`/api/scorecards/${encodeURIComponent(d.scorecard_id)}`, { method: 'PUT', body: JSON.stringify(d) });
      showToast(`Ficha "${d.name}" atualizada com sucesso!`);
    }
    closeModal();
    await renderScorecardsManagerView();
  } catch (err) { showToast(err.message); }
}

async function deactivateScorecard(scorecardId) {
  if (!confirm(`Desativar a ficha ${scorecardId}? Monitorias antigas continuam preservadas.`)) return;
  try {
    await apiRequest(`/api/scorecards/${encodeURIComponent(scorecardId)}`, { method: 'DELETE' });
    showToast(`Ficha ${scorecardId} desativada.`);
    await renderScorecardsManagerView();
  } catch (err) { showToast(err.message); }
}

/* ==================== DETAIL MODAL (AGENT OPEN SCORECARD & WORKFLOW) ==================== */
function openEvaluationDetail(evalId) {
  const ev = state.evaluations.find(x => x.evaluation_id === evalId);
  if (!ev) return;
  const isAgent = state.user.role === 'agent';
  const disputeMap = {};
  (ev.disputes || []).forEach(d => { disputeMap[d.field_id] = d.reason; });

  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;border-bottom:1px solid var(--border);padding-bottom:14px;margin-bottom:16px">
      <div>
        <span class="badge ${ev.channel === 'Voz' ? 'badge-voice' : 'badge-chat'}">${escapeHtml(ev.scorecard_name)} · ${escapeHtml(ev.channel)}</span>
        ${ev.is_above_target ? `<span class="badge badge-gold" style="margin-left:6px">★ ATENDIMENTO ACIMA DA META</span>` : ''}
        ${ev.is_confidential ? `<span class="badge badge-danger" style="margin-left:6px">SIGILOSA · OCULTA PARA AGENTE</span>` : ''}
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:20px;color:var(--sidebar-bg);margin-top:6px">${escapeHtml(ev.evaluation_id)}</h2>
        <div style="font-size:12.5px;color:var(--text-muted);margin-top:2px">
          <b>Operador:</b> ${escapeHtml(ev.agent_name)} (Mat. ${escapeHtml(ev.agent_employee_id)}) · <b>Contato:</b> ${escapeHtml(ev.contact_date)} ${escapeHtml(ev.contact_time)} · <b>Cliente:</b> ${escapeHtml(ev.customer_id || '—')} (${escapeHtml(ev.product)}) · <b>Protocolo:</b> ${escapeHtml(ev.protocol || '—')}
        </div>
      </div>
      <div style="display:flex;gap:8px;align-items:center">
        <span class="badge ${ev.final_score >= 85 ? 'badge-success' : (ev.final_score === 0 ? 'badge-danger' : 'badge-warning')}" style="font-size:16px;padding:7px 16px">Nota: ${ev.final_score}</span>
        <button class="btn btn-secondary btn-sm" onclick="exportEvaluationPdf('${escapeHtml(ev.evaluation_id)}')">Baixar PDF</button>
        <button class="btn btn-ghost btn-sm" onclick="closeModal()">Fechar</button>
      </div>
    </div>

    ${ev.media_type === 'audio' && ev.media_url ? `<div class="audio-player-box" style="margin-bottom:14px"><div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:6px"><span style="font-size:11.5px;font-weight:700;color:#D8EFEA">🎧 ${escapeHtml((ev.media_url || '').split('/').pop())}</span><div style="display:flex;gap:6px"><a class="btn btn-sm" style="background:#32A89C;color:#11302A;text-decoration:none;font-weight:700" href="${escapeHtml(ev.media_url)}" download>⇩ Baixar .wav</a><button type="button" class="btn btn-sm" style="background:rgba(255,255,255,.15);color:#fff" onclick="closeModal();navigateTo('ai-qa').then(()=>{aiQaState.subTab='wavs';renderAiQaView();})">Biblioteca 60 .wav</button></div></div><audio controls preload="metadata" src="${escapeHtml(ev.media_url)}"></audio></div>` : ''}

    ${ev.agent_kpis_snapshot && Object.keys(ev.agent_kpis_snapshot).length ? `
      <div class="kpi-strip" style="margin-bottom:14px">
        <strong style="font-size:12px;color:var(--sidebar-bg)">KPIs do Operador no Momento da Monitoria (${escapeHtml(ev.agent_kpis_snapshot.period_label || 'Nov/2026')} · Quartil ${escapeHtml(ev.agent_kpis_snapshot.fcr_quartile || '—')})</strong>
        <div class="kpi-strip-grid">
          <div class="kpi-pill ${kpiStatusClass('qa', ev.agent_kpis_snapshot.qa_score)}"><small>Nota QA</small><b>${Number(ev.agent_kpis_snapshot.qa_score || 0).toFixed(1)}</b></div>
          <div class="kpi-pill ${kpiStatusClass('csat', ev.agent_kpis_snapshot.csat)}"><small>CSAT</small><b>${Number(ev.agent_kpis_snapshot.csat || 0).toFixed(2)}</b></div>
          <div class="kpi-pill ${kpiStatusClass('rec24', ev.agent_kpis_snapshot.recontact_24h_pct)}"><small>Recontato 24h</small><b>${Number(ev.agent_kpis_snapshot.recontact_24h_pct || 0).toFixed(1)}%</b></div>
          <div class="kpi-pill ${kpiStatusClass('tma', ev.agent_kpis_snapshot.tma_sec)}"><small>TMA / TPH</small><b>${ev.agent_kpis_snapshot.tma_sec || 0}s · ${Number(ev.agent_kpis_snapshot.tph || 0).toFixed(1)}</b></div>
        </div>
        ${ev.agent_kpis_snapshot.correlation_note ? `<div style="margin-top:6px;font-size:11.5px;color:var(--text-muted)"><b>Correlação:</b> ${escapeHtml(ev.agent_kpis_snapshot.correlation_note)}</div>` : ''}
      </div>` : ''}

    ${ev.fcr_details && Object.keys(ev.fcr_details).length ? `
      <div style="background:#F3FBF9;border-left:4px solid var(--brand-dark);border-radius:10px;padding:12px 14px;margin-bottom:14px;font-size:12.5px">
        <strong style="color:var(--brand-dark);text-transform:uppercase;font-size:11.5px">Dados da Rechamada · 1º × 2º Atendimento (FCR 24h)</strong>
        <div style="margin-top:6px;display:grid;grid-template-columns:repeat(3,1fr);gap:8px">
          <div><b>1º Protocolo:</b> ${escapeHtml(ev.fcr_details.first_protocol || '—')}</div>
          <div><b>2º Protocolo:</b> ${escapeHtml(ev.fcr_details.second_protocol || '—')}</div>
          <div><b>Quartil / Intervalo:</b> ${escapeHtml(ev.fcr_details.fcr_quartile || '—')} · ${escapeHtml(ev.fcr_details.return_interval || '—')}</div>
          <div><b>Mesmo motivo?</b> ${escapeHtml(ev.fcr_details.same_reason || '—')}</div>
          <div><b>Resolvido no 2º?</b> ${escapeHtml(ev.fcr_details.resolved_second || '—')}</div>
          <div><b>Canal 2º contato:</b> ${escapeHtml(ev.fcr_details.second_channel || '—')}</div>
        </div>
        ${ev.fcr_details.fcr_root_cause ? `<div style="margin-top:6px"><b>Causa raiz (visão monitor):</b> ${escapeHtml(ev.fcr_details.fcr_root_cause)}</div>` : ''}
        ${ev.fcr_details.journey_summary ? `<div style="margin-top:4px"><b>Jornada 1º → 2º:</b> ${escapeHtml(ev.fcr_details.journey_summary)}</div>` : ''}
      </div>` : ''}

    <div class="grid-2" style="margin-bottom:16px">
      <div style="background:var(--success-bg);border-radius:12px;padding:12px 14px"><strong style="font-size:11.5px;color:var(--success);text-transform:uppercase">Pontos Fortes</strong><div style="font-size:13px;margin-top:4px">${escapeHtml(ev.strengths || '—')}</div></div>
      <div style="background:var(--warning-bg);border-radius:12px;padding:12px 14px"><strong style="font-size:11.5px;color:var(--warning);text-transform:uppercase">Oportunidades de Melhoria</strong><div style="font-size:13px;margin-top:4px">${escapeHtml(ev.improvements || '—')}</div></div>
    </div>

    ${ev.agent_message ? `<div style="background:var(--brand-tint);border-left:4px solid var(--brand-dark);border-radius:10px;padding:12px 14px;margin-bottom:16px"><strong style="font-size:11.5px;color:var(--brand-dark);text-transform:uppercase">Recado para o Operador (${escapeHtml(ev.evaluator_name)})</strong><div style="font-size:13px;margin-top:4px">${escapeHtml(ev.agent_message)}</div></div>` : ''}

    <h3 style="font-size:13px;text-transform:uppercase;color:var(--sidebar-bg);margin-bottom:10px">Critérios Avaliados na Ficha</h3>
    <div style="border:1px solid var(--border);border-radius:12px;overflow:hidden;margin-bottom:16px">
      ${(ev.items || []).map(it => {
        const cls = it.answer === 'Conforme' ? 'badge-success' : (it.answer === 'Parcial' ? 'badge-warning' : (it.answer === 'N/A' ? '' : 'badge-danger'));
        const existingDispute = disputeMap[it.id] || '';
        return `<div style="padding:12px 14px;border-bottom:1px solid var(--border)">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:10px">
            <div style="font-size:13px">${it.code ? `<span class="item-code-pill">${escapeHtml(it.code)}</span>` : ''}<b>${escapeHtml(it.label)}</b>${it.comment ? `<div style="font-size:12px;color:var(--text-muted);margin-top:4px">Obs. avaliador: ${escapeHtml(it.comment)}</div>` : ''}</div>
            <span class="badge ${cls}">${escapeHtml(it.answer)}</span>
          </div>
          ${existingDispute ? `<div style="margin-top:8px;background:var(--danger-bg);padding:8px 10px;border-radius:8px;font-size:12px;color:var(--danger)"><b>Contestação do agente neste item:</b> ${escapeHtml(existingDispute)}</div>` : ''}
          ${isAgent && ev.workflow_status === 'Aguardando ciência do agente' ? `
            <div style="margin-top:8px">
              <label style="display:inline-flex;align-items:center;gap:6px;font-size:11.5px;color:var(--danger);font-weight:600;cursor:pointer">
                <input type="checkbox" class="dispute-checkbox" data-id="${escapeHtml(it.id)}" data-label="${escapeHtml(it.label)}" onchange="document.getElementById('disputeReason_${escapeHtml(it.id)}').classList.toggle('hidden', !this.checked)">
                Não concordo — solicitar contestação neste campo
              </label>
              <input id="disputeReason_${escapeHtml(it.id)}" class="hidden" placeholder="Explique por que discorda deste item..." style="width:100%;margin-top:6px;padding:7px 10px;border:1px solid #E8B4B4;border-radius:8px;font-size:12px">
            </div>` : ''}
        </div>`;
      }).join('')}
    </div>

    ${ev.transcript ? `<details style="margin-bottom:16px"><summary style="cursor:pointer;font-weight:700;font-size:12.5px;color:var(--brand-dark)">Ver transcrição / registro do contato</summary><div class="transcript-stream" id="modalTranscriptStream" style="margin-top:8px"></div></details>` : ''}

    ${ev.qa_decision ? `<div style="background:#F2F6F5;border-radius:12px;padding:12px 14px;margin-bottom:14px;font-size:12.5px"><b>Parecer da Qualidade (${escapeHtml(ev.qa_decision)} · ${escapeHtml(ev.adjudicated_by)}):</b> ${escapeHtml(ev.qa_rationale)}</div>` : ''}
    ${ev.closed_by_supervisor ? `<div style="background:var(--success-bg);border-radius:12px;padding:12px 14px;margin-bottom:14px;font-size:12.5px;color:var(--success)"><b>Feedback fechado pela Supervisão (${escapeHtml(ev.closed_by_supervisor)} em ${escapeHtml(ev.closed_at)}):</b> ${escapeHtml(ev.supervisor_notes || 'Aplicado com sucesso.')}</div>` : ''}

    ${isAgent && ev.workflow_status === 'Aguardando ciência do agente' ? `
      <div class="otp-panel">
        <div style="font-size:13px;font-weight:700;color:var(--sidebar-bg)">Aprovação &amp; Ciência da Monitoria (Senha Única)</div>
        <p style="font-size:12px;color:var(--text-muted);margin-top:3px">Para aprovar e registrar ciência desta ficha, digite exatamente a senha única abaixo. Se marcou algum item para contestar, clique em "Enviar Contestação".</p>
        <div class="otp-code-display">${escapeHtml(ev.agent_otp_code)}</div>
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-top:8px">
          <input id="otpConfirmInput" placeholder="Digite a senha única (${escapeHtml(ev.agent_otp_code)})" style="max-width:260px;padding:9px 12px;border:1.5px solid var(--brand-dark);border-radius:10px;text-transform:uppercase;font-weight:700">
          <button class="btn" onclick="approveWithOtp('${escapeHtml(ev.evaluation_id)}')">Aprovar Monitoria</button>
          <button class="btn btn-danger" onclick="submitDisputes('${escapeHtml(ev.evaluation_id)}')">Enviar Contestação dos Campos Marcados</button>
        </div>
      </div>` : ''}

    ${hasPermission('close_feedback') && ev.workflow_status !== 'Fechada pelo supervisor' ? `
      <div style="background:#F7FAF9;border:1px solid var(--border);border-radius:12px;padding:14px;margin-top:12px">
        <strong style="font-size:12.5px;color:var(--sidebar-bg)">Fechamento de Feedback (Supervisão)</strong>
        <div style="display:flex;gap:8px;margin-top:8px;flex-wrap:wrap">
          <input id="supervisorCloseNotes" placeholder="Registro breve do alinhamento / plano de ação com o operador..." style="flex:1;min-width:240px;padding:8px 10px;border:1px solid var(--border);border-radius:8px">
          <button class="btn" onclick="closeFeedback('${escapeHtml(ev.evaluation_id)}')">Fechar Monitoria</button>
        </div>
      </div>` : ''}

    ${hasPermission('adjudicate_dispute') && ev.workflow_status === 'Em contestação' ? `
      <div style="background:#FFF6F6;border:1.5px solid #F2BABA;border-radius:12px;padding:14px;margin-top:12px">
        <strong style="font-size:12.5px;color:var(--danger)">Julgamento de Contestação (Qualidade)</strong>
        <div style="display:grid;grid-template-columns:1fr 140px;gap:8px;margin:8px 0">
          <input id="qaRationaleInput" placeholder="Parecer técnico fundamentado da Qualidade..." style="padding:8px 10px;border:1px solid var(--border);border-radius:8px">
          <input id="qaRevisedScoreInput" type="number" min="0" max="100" placeholder="Nova nota (opc.)" style="padding:8px 10px;border:1px solid var(--border);border-radius:8px">
        </div>
        <div style="display:flex;gap:8px">
          <button class="btn" onclick="adjudicateDispute('${escapeHtml(ev.evaluation_id)}','Procedente')">Julgar Procedente</button>
          <button class="btn btn-danger" onclick="adjudicateDispute('${escapeHtml(ev.evaluation_id)}','Improcedente')">Julgar Improcedente</button>
        </div>
      </div>` : ''}
  `;

  if (ev.transcript) renderTranscript('modalTranscriptStream', ev.transcript, 'all');
  document.getElementById('detailModal').classList.remove('hidden');
}

function closeModal() { document.getElementById('detailModal').classList.add('hidden'); }

async function approveWithOtp(evalId) {
  try {
    await apiRequest(`/api/evaluations/${evalId}/approve`, { method: 'POST', body: JSON.stringify({ otp_code: document.getElementById('otpConfirmInput').value.trim() }) });
    showToast('Monitoria aprovada com senha única!');
    closeModal();
    await fetchEvaluations(); renderSidebar(); renderEvaluationsView();
  } catch (err) { showToast(err.message); }
}

async function submitDisputes(evalId) {
  const checked = [...document.querySelectorAll('.dispute-checkbox:checked')];
  const disputes = checked.map(c => ({
    field_id: c.dataset.id,
    field_label: c.dataset.label,
    reason: (document.getElementById(`disputeReason_${c.dataset.id}`)?.value || '').trim(),
  })).filter(d => d.reason);
  if (!disputes.length) { showToast('Marque ao menos um item e informe o motivo da contestação.'); return; }
  try {
    await apiRequest(`/api/evaluations/${evalId}/dispute`, { method: 'POST', body: JSON.stringify({ disputes }) });
    showToast('Contestação enviada para análise da Qualidade!');
    closeModal();
    await fetchEvaluations(); renderSidebar(); renderEvaluationsView();
  } catch (err) { showToast(err.message); }
}

async function closeFeedback(evalId) {
  try {
    await apiRequest(`/api/evaluations/${evalId}/close`, { method: 'POST', body: JSON.stringify({ supervisor_notes: document.getElementById('supervisorCloseNotes').value.trim() }) });
    showToast('Monitoria fechada pela supervisão!');
    closeModal();
    await fetchEvaluations(); renderSidebar(); renderEvaluationsView();
  } catch (err) { showToast(err.message); }
}

async function adjudicateDispute(evalId, decision) {
  try {
    await apiRequest(`/api/evaluations/${evalId}/adjudicate`, {
      method: 'POST',
      body: JSON.stringify({
        decision,
        rationale: document.getElementById('qaRationaleInput').value.trim() || 'Revisado pela Qualidade.',
        revised_score: document.getElementById('qaRevisedScoreInput').value,
      }),
    });
    showToast(`Contestação julgada como ${decision}!`);
    closeModal();
    await fetchEvaluations(); renderSidebar(); renderEvaluationsView();
  } catch (err) { showToast(err.message); }
}

function exportEvaluationPdf(evalId) {
  const ev = state.evaluations.find(x => x.evaluation_id === evalId);
  if (!ev) return;
  document.getElementById('printContainer').innerHTML = `
    <div style="border-bottom:3px solid #2E8C83;padding-bottom:12px;margin-bottom:16px;display:flex;justify-content:space-between;align-items:center">
      <div><h1 style="font-size:20px;color:#162221">CAJUÍ QA · FICHA DE MONITORIA</h1><div style="font-size:12px;color:#555">${escapeHtml(ev.scorecard_name)} · ${escapeHtml(ev.evaluation_id)}</div></div>
      <div style="font-size:28px;font-weight:900;color:${ev.final_score >= 85 ? '#1B8755' : '#C83A3A'}">Nota: ${ev.final_score}</div>
    </div>
    <table style="width:100%;border-collapse:collapse;margin-bottom:16px;font-size:12px">
      <tr><td style="padding:6px;border:1px solid #ddd"><b>Operador:</b> ${escapeHtml(ev.agent_name)} (${escapeHtml(ev.agent_employee_id)})</td><td style="padding:6px;border:1px solid #ddd"><b>Supervisor:</b> ${escapeHtml(ev.supervisor_name)}</td></tr>
      <tr><td style="padding:6px;border:1px solid #ddd"><b>Avaliador:</b> ${escapeHtml(ev.evaluator_name)} (${ROLE_LABELS[ev.evaluator_role]})</td><td style="padding:6px;border:1px solid #ddd"><b>Canal / Produto:</b> ${escapeHtml(ev.channel)} · ${escapeHtml(ev.product)}</td></tr>
      <tr><td style="padding:6px;border:1px solid #ddd"><b>Cliente / Protocolo:</b> ${escapeHtml(ev.customer_id || '—')} · ${escapeHtml(ev.protocol || '—')}</td><td style="padding:6px;border:1px solid #ddd"><b>Data / Hora:</b> ${escapeHtml(ev.contact_date)} ${escapeHtml(ev.contact_time)}</td></tr>
      <tr><td style="padding:6px;border:1px solid #ddd"><b>Pilar de Causa Raiz:</b> ${escapeHtml(ev.root_cause_pillar)}</td><td style="padding:6px;border:1px solid #ddd"><b>Status:</b> ${escapeHtml(ev.workflow_status)}</td></tr>
    </table>
    <table style="width:100%;border-collapse:collapse;font-size:11.5px;margin-bottom:14px">
      <tr><th style="text-align:left;padding:6px;border:1px solid #ddd;background:#f4f7f6">Critério</th><th style="padding:6px;border:1px solid #ddd;background:#f4f7f6">Resultado</th><th style="text-align:left;padding:6px;border:1px solid #ddd;background:#f4f7f6">Observação</th></tr>
      ${(ev.items || []).map(it => `<tr><td style="padding:6px;border:1px solid #ddd">${escapeHtml(it.label)}</td><td style="padding:6px;border:1px solid #ddd;text-align:center"><b>${escapeHtml(it.answer)}</b></td><td style="padding:6px;border:1px solid #ddd">${escapeHtml(it.comment || '—')}</td></tr>`).join('')}
    </table>
    <p style="font-size:12px;margin-bottom:6px"><b>Pontos Fortes:</b> ${escapeHtml(ev.strengths || '—')}</p>
    <p style="font-size:12px;margin-bottom:6px"><b>Oportunidades:</b> ${escapeHtml(ev.improvements || '—')}</p>
    <p style="font-size:12px;margin-bottom:14px"><b>Recado ao Operador:</b> ${escapeHtml(ev.agent_message || '—')}</p>
    <div style="font-size:11px;color:#555;border-top:1px solid #ddd;padding-top:8px">
      Assinatura eletrônica do agente: ${ev.agent_approved_at ? `Validada com senha única em ${escapeHtml(ev.agent_approved_at)}` : 'Pendente de aprovação do agente'} · Emitido via Cajuí QA
    </div>`;
  window.print();
}

/* ==================== POWER BI INTERACTIVE OPERATIONAL ANALYTICS ==================== */
const CHART_PALETTE = ['#2E8C83', '#4FB3A9', '#C9A27A', '#6D5BD0', '#E07A5F', '#3D85C6', '#D4A017', '#5E8C61', '#C83A3A', '#7A6C5D', '#1F6F78', '#A569BD'];

function showPbiTooltip(ev, htmlContent) {
  const tip = document.getElementById('pbiTooltip');
  if (!tip) return;
  tip.innerHTML = htmlContent;
  tip.classList.add('visible');
  const x = Math.min(window.innerWidth - 305, Math.max(12, ev.clientX + 14));
  const y = Math.min(window.innerHeight - 130, Math.max(12, ev.clientY + 14));
  tip.style.left = `${x}px`;
  tip.style.top = `${y}px`;
}

function hidePbiTooltip() {
  document.getElementById('pbiTooltip')?.classList.remove('visible');
}

function renderSvgDonutChart(slices, centerLabel = '', centerSub = '', filterKey = '') {
  const clean = (slices || []).filter(s => Number(s.value || 0) > 0);
  const total = clean.reduce((a, b) => a + Number(b.value), 0);
  if (!total) {
    return '<div style="padding:26px;text-align:center;color:var(--text-muted);font-size:12px">Sem dados neste filtro.</div>';
  }
  const activeVal = filterKey ? (state.analyticsFilters[filterKey] || '') : '';
  const r = 58, cx = 80, cy = 80, circ = 2 * Math.PI * r;
  let offset = 0;
  const arcs = clean.map((s, idx) => {
    const frac = Number(s.value) / total;
    const dash = Math.max(2, frac * circ);
    const color = s.color || CHART_PALETTE[idx % CHART_PALETTE.length];
    const fVal = s.filterValue !== undefined ? s.filterValue : s.label;
    const isSel = filterKey && activeVal === fVal;
    const dim = filterKey && activeVal && !isSel ? 'opacity="0.32"' : '';
    const tipHtml = `<strong>${escapeHtml(s.label)}</strong>Volume: <b>${s.value}</b> (${(frac * 100).toFixed(1)}%)${s.avg_score !== undefined ? `<br>Nota Média QA: <b>${s.avg_score}</b>` : ''}${s.zeroed_pct !== undefined ? ` · NCG: <b>${s.zeroed_pct}%</b>` : ''}${filterKey ? '<br><span style="color:#A8F5EC">Clique para filtrar todo o painel</span>' : ''}`;
    const clickAttr = filterKey ? `onclick="toggleAnalyticsCrossFilter('${filterKey}','${String(fVal).replace(/'/g, "\\'")}')"` : '';
    const el = `<circle class="pbi-interactive-slice ${isSel ? 'selected' : ''}" ${dim} r="${r}" cx="${cx}" cy="${cy}" fill="transparent" stroke="${color}" stroke-width="25" stroke-dasharray="${dash.toFixed(2)} ${(circ - dash).toFixed(2)}" stroke-dashoffset="${(-offset).toFixed(2)}" transform="rotate(-90 ${cx} ${cy})" ${clickAttr} onmousemove="showPbiTooltip(event, '${tipHtml.replace(/'/g, "\\'")}')" onmouseleave="hidePbiTooltip()"></circle>`;
    offset += dash;
    return el;
  }).join('');

  const legend = clean.map((s, idx) => {
    const pct = ((Number(s.value) / total) * 100).toFixed(1).replace('.', ',');
    const color = s.color || CHART_PALETTE[idx % CHART_PALETTE.length];
    const fVal = s.filterValue !== undefined ? s.filterValue : s.label;
    const isSel = filterKey && activeVal === fVal;
    const clickAttr = filterKey ? `onclick="toggleAnalyticsCrossFilter('${filterKey}','${String(fVal).replace(/'/g, "\\'")}')"` : '';
    return `<div class="pie-legend-row ${filterKey ? 'clickable' : ''} ${isSel ? 'active-flt' : ''}" ${clickAttr} title="${escapeHtml(s.label)}">
      <span class="pie-dot" style="background:${color}"></span>
      <span class="pie-legend-name">${escapeHtml(s.label)}</span>
      <span class="pie-legend-val">${s.value} <small style="color:var(--text-muted);font-weight:500">(${pct}%)</small></span>
    </div>`;
  }).join('');

  return `<div class="pie-card-body">
    <svg width="160" height="160" viewBox="0 0 160 160" style="flex-shrink:0;overflow:visible">
      <circle r="${r}" cx="${cx}" cy="${cy}" fill="transparent" stroke="var(--border)" stroke-width="25" opacity="0.3"></circle>
      ${arcs}
      <text x="${cx}" y="${cy - 2}" text-anchor="middle" font-family="Archivo Black,sans-serif" font-size="20" fill="currentColor">${escapeHtml(centerLabel || String(total))}</text>
      <text x="${cx}" y="${cy + 14}" text-anchor="middle" font-size="10" font-weight="700" fill="var(--text-muted)">${escapeHtml(centerSub || 'total')}</text>
    </svg>
    <div class="pie-legend">${legend}</div>
  </div>`;
}

function renderPbiComboTrendSvg(trend) {
  if (!trend || !trend.length) {
    return '<div style="padding:28px;text-align:center;color:var(--text-muted);font-size:12px">Finalize monitorias para visualizar a série temporal interativa.</div>';
  }
  const w = 660, h = 215, padL = 36, padR = 36, padT = 22, padB = 34;
  const cw = w - padL - padR, ch = h - padT - padB;
  const maxCnt = Math.max(2, ...trend.map(d => d.count));
  const stepX = cw / Math.max(1, trend.length);
  const barW = Math.min(34, Math.max(12, stepX * 0.46));

  const gridLines = [0, 25, 50, 75, 100].map(val => {
    const y = padT + ch - (val / 100) * ch;
    return `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${w - padR}" y2="${y.toFixed(1)}" stroke="var(--border)" stroke-dasharray="${val === 90 ? '4 4' : '2 3'}" opacity="0.7"></line>
            <text x="${padL - 6}" y="${(y + 3).toFixed(1)}" text-anchor="end" font-size="9.5" fill="var(--text-muted)">${val}</text>`;
  }).join('');

  const metaY = padT + ch - (90 / 100) * ch;
  const pts = [];
  const bars = trend.map((d, i) => {
    const cx = padL + stepX * i + stepX / 2;
    const bh = Math.max(6, (d.count / maxCnt) * (ch * 0.65));
    const by = padT + ch - bh;
    const ly = padT + ch - (Math.max(0, Math.min(100, d.avg_score)) / 100) * ch;
    pts.push(`${cx.toFixed(1)},${ly.toFixed(1)}`);
    const tip = `<strong>Data: ${escapeHtml(d.date)}</strong>Volume: <b>${d.count} monitoria(s)</b><br>Nota Média QA: <b>${d.avg_score}</b> (Meta ≥ 90)<br>NCG Zeradas: <b>${d.ncg_count}</b> · ★ Acima Meta: <b>${d.above_target}</b>`;
    return `<g onmousemove="showPbiTooltip(event,'${tip.replace(/'/g, "\\'")}')" onmouseleave="hidePbiTooltip()" style="cursor:pointer">
      <rect x="${(cx - barW / 2).toFixed(1)}" y="${by.toFixed(1)}" width="${barW.toFixed(1)}" height="${bh.toFixed(1)}" rx="5" fill="#4FB3A9" opacity="0.34"></rect>
      <text x="${cx.toFixed(1)}" y="${(by - 4).toFixed(1)}" text-anchor="middle" font-size="9" font-weight="700" fill="var(--brand-dark)">${d.count}</text>
      <text x="${cx.toFixed(1)}" y="${h - 10}" text-anchor="middle" font-size="9.5" fill="var(--text-muted)">${escapeHtml(d.label)}</text>
    </g>`;
  }).join('');

  const dots = trend.map((d, i) => {
    const cx = padL + stepX * i + stepX / 2;
    const ly = padT + ch - (Math.max(0, Math.min(100, d.avg_score)) / 100) * ch;
    const col = d.avg_score >= 90 ? '#1B8755' : (d.avg_score >= 75 ? '#D4A017' : '#C83A3A');
    const tip = `<strong>Data: ${escapeHtml(d.date)}</strong>Nota Média QA: <b>${d.avg_score}</b><br>Volume: <b>${d.count}</b> · NCG: <b>${d.ncg_count}</b>`;
    return `<circle cx="${cx.toFixed(1)}" cy="${ly.toFixed(1)}" r="5" fill="${col}" stroke="#fff" stroke-width="2" style="cursor:pointer" onmousemove="showPbiTooltip(event,'${tip.replace(/'/g, "\\'")}')" onmouseleave="hidePbiTooltip()"></circle>`;
  }).join('');

  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto;display:block">
    ${gridLines}
    <line x1="${padL}" y1="${metaY.toFixed(1)}" x2="${w - padR}" y2="${metaY.toFixed(1)}" stroke="#1B8755" stroke-width="1.5" stroke-dasharray="5 4"></line>
    <text x="${w - padR + 4}" y="${(metaY + 3).toFixed(1)}" font-size="9" font-weight="700" fill="#1B8755">Meta 90</text>
    ${bars}
    ${pts.length > 1 ? `<polyline fill="none" stroke="#162221" stroke-width="2.4" points="${pts.join(' ')}"></polyline>` : ''}
    ${dots}
  </svg>`;
}

/*__ANALYTICS_V12_JS__*/

/* ==================== ENTERPRISE QA CALIBRATION SUITE (COPC / IRR / NOTA 100 / WEEKLY SCHEDULE) ==================== */
const CALIBRATION_MODELS = [
  'Analista × Supervisores',
  'Analista × Monitores',
  'Monitor × Supervisores',
  'Monitor × Cliente / BPO',
  'Monitor × IA Cajuí',
  'Contra-Monitoria Nota 100 (Spot-Check)',
];

function setCalibrationTab(tab) {
  state.calibrationTab = tab;
  renderCalibrationView(true);
}

function setCalibrationModelFilter(m) {
  state.calibrationModelFilter = m;
  renderCalibrationView(true);
}

async function renderCalibrationView(useCache = false) {
  const container = document.getElementById('view-calibration');
  if (!useCache || !state.calibrationData) {
    container.innerHTML = '<div class="card" style="padding:28px;text-align:center;color:var(--text-muted)">Carregando Módulo de Calibração QA (COPC · Match · Contra-Monitoria Nota 100)...</div>';
    try {
      state.calibrationData = await apiRequest('/api/calibrations');
    } catch (err) {
      container.innerHTML = `<div class="card" style="border-left:4px solid var(--danger)">Erro ao carregar calibração: ${escapeHtml(err.message)}</div>`;
      return;
    }
  }
  const d = state.calibrationData;
  const k = d.kpis || {};
  const sessions = d.sessions || [];
  const filteredSessions = state.calibrationModelFilter === 'Todos'
    ? sessions
    : sessions.filter(s => s.calibration_model === state.calibrationModelFilter);
  const tab = state.calibrationTab || 'sessions';
  const canManage = hasPermission('manage_users');

  container.innerHTML = `
    <div class="card" style="background:linear-gradient(125deg,#132322 0%,#21403D 100%);color:#fff;border:0">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:14px">
        <div>
          <span style="font-size:11px;text-transform:uppercase;letter-spacing:.12em;color:var(--brand-primary);font-weight:700">Benchmark COPC · Inter-Rater Reliability (IRR) &amp; Audit-the-Auditor</span>
          <h2 style="font-family:'Archivo Black',sans-serif;font-size:20px;margin:4px 0;color:#fff">Central de Calibração QA &amp; Alinhamento Operacional</h2>
          <p style="font-size:12.5px;color:#C8DDD9;max-width:760px">Calibrações cegas entre <b>Analista × Supervisores</b>, <b>Analista × Monitores</b>, <b>Monitor × Cliente/BPO</b> e <b>Humano × IA</b>, além de <b>Contra-Monitoria de Notas 100</b> (detecção de viés de leniência / Falso 100) com agenda semanal integrada.</p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          ${canManage ? `<button class="btn" style="background:var(--brand-primary);color:#11201F" onclick="openNewCalibrationModal()">+ Nova Sessão de Calibração</button>` : ''}
          <button class="btn btn-ghost" style="color:#fff;border-color:rgba(255,255,255,.3)" onclick="renderCalibrationView(false)">↻ Atualizar</button>
        </div>
      </div>
    </div>

    <div class="stats-grid">
      <div class="stat-card"><div><small>Match Geral (Meta COPC ≥ 85%)</small><b style="color:${k.global_match_pct >= 85 ? 'var(--success)' : 'var(--warning)'}">${k.global_match_pct}%</b><span>Tolerância padrão ±5 pts + acerto NCG</span></div><div class="stat-icon"><svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg></div></div>
      <div class="stat-card"><div><small>Match Crítico NCG (Meta ≥ 95%)</small><b style="color:${k.global_ncg_match_pct >= 95 ? 'var(--success)' : 'var(--danger)'}">${k.global_ncg_match_pct}%</b><span>Alinhamento em erros graves eliminatórios</span></div><div class="stat-icon" style="background:var(--success-bg);color:var(--success)"><svg class="icon" viewBox="0 0 24 24"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg></div></div>
      <div class="stat-card"><div><small>Falsos 100 Detectados (Leniência)</small><b style="color:${k.false_100_detected > 0 ? 'var(--danger)' : 'var(--success)'}">${k.false_100_detected}</b><span>Notas 100 da operação rebaixadas pela QA</span></div><div class="stat-icon" style="background:var(--danger-bg);color:var(--danger)"><svg class="icon" viewBox="0 0 24 24"><path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg></div></div>
      <div class="stat-card"><div><small>Sessões &amp; Participação Média</small><b>${k.total_sessions}</b><span>${k.open_sessions} ativa(s) · média de ${k.avg_participants} avaliadores/sessão</span></div><div class="stat-icon" style="background:var(--ai-bg);color:var(--ai-accent)"><svg class="icon" viewBox="0 0 24 24"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/></svg></div></div>
    </div>

    <div class="cal-tabs">
      <button type="button" class="cal-tab-btn ${tab === 'sessions' ? 'active' : ''}" onclick="setCalibrationTab('sessions')">🎯 Sessões &amp; Match (${sessions.length})</button>
      <button type="button" class="cal-tab-btn ${tab === 'nota100' ? 'active' : ''}" onclick="setCalibrationTab('nota100')">🔍 Contra-Monitoria Nota 100 (${(d.nota100_candidates || []).length})</button>
      <button type="button" class="cal-tab-btn ${tab === 'leaderboard' ? 'active' : ''}" onclick="setCalibrationTab('leaderboard')">📊 Ranking de Match &amp; Viés (${(d.leaderboard || []).length})</button>
      <button type="button" class="cal-tab-btn ${tab === 'schedule' ? 'active' : ''}" onclick="setCalibrationTab('schedule')">📅 Agenda Semanal (${(d.schedule || []).length})</button>
    </div>

    ${tab === 'sessions' ? `
      <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:14px">
        ${['Todos', ...CALIBRATION_MODELS].map(m => `<button type="button" class="btn btn-sm ${state.calibrationModelFilter === m ? '' : 'btn-ghost'}" onclick="setCalibrationModelFilter('${m.replace(/'/g, "\\'")}')">${escapeHtml(m)}</button>`).join('')}
      </div>
      <div style="display:grid;gap:14px">
        ${filteredSessions.length ? filteredSessions.map(s => {
          const modelExplainMap = {
            'Analista × Supervisores': 'Alinhamento de critério entre Qualidade e Liderança Operacional sobre um caso real (benchmark Master/COPC).',
            'Analista × Monitores': 'Alinhamento interno cego da equipe de Qualidade para eliminar divergências entre monitores.',
            'Monitor × Supervisores': 'Calibração conjunta entre monitoria e supervisão direta da operação.',
            'Monitor × Cliente / BPO': 'Validação externa de régua de qualidade entre operação, Diretoria CX / Cliente e IA.',
            'Monitor × IA Cajuí': 'Benchmark de aderência Humano × Inteligência Artificial Cajuí sobre o mesmo contato.',
            'Contra-Monitoria Nota 100 (Spot-Check)': 'Auditoria reversa (Audit-the-Auditor) em monitorias nota 100 para combater viés de leniência (Falso 100).',
          };
          const modelExplain = modelExplainMap[s.calibration_model] || 'Sessão estruturada de alinhamento de régua QA (COPC).';
          const hasAudio = Boolean(s.media_url && (s.media_type === 'audio' || /\.(wav|mp3|webm|m4a|ogg)$/i.test(s.media_url)));
          const hasChat = Boolean(s.transcript && !hasAudio);
          return `
          <div class="card" style="margin:0;border-left:4px solid ${s.match_pct >= 85 ? 'var(--success)' : (s.match_pct >= 60 ? 'var(--warning)' : 'var(--danger)')}">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:10px;margin-bottom:10px">
              <div style="flex:1;min-width:260px">
                <div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-bottom:4px">
                  <span class="badge badge-voice">${escapeHtml(s.calibration_model)}</span>
                  <span class="badge ${s.status === 'Encerrada' ? 'badge-success' : 'badge-warning'}">${escapeHtml(s.status)}</span>
                  ${s.blind_mode ? '<span class="badge" style="background:var(--ai-bg);color:var(--ai-accent)">🙈 Modo Cego</span>' : '<span class="badge">👁 Notas Reveladas</span>'}
                  ${s.scheduled_for ? `<span class="badge">📅 ${escapeHtml(s.scheduled_for)}</span>` : ''}
                  ${hasAudio ? '<span class="badge badge-success">🎧 Áudio anexado</span>' : (hasChat ? '<span class="badge badge-success">💬 Chat anexado</span>' : '')}
                  ${s.system_evidence_url ? '<span class="badge badge-voice">🖼 Print CRM</span>' : ''}
                </div>
                <h3 style="font-size:15.5px;margin:2px 0">${escapeHtml(s.title)}</h3>
                <div style="font-size:12px;color:var(--text-muted)">
                  Contato: <b>${escapeHtml(s.evaluation_id || 'Avulso')}</b> · Ficha: <b>${escapeHtml(s.scorecard_name)}</b> · Operador: <b>${escapeHtml(s.agent_name)}</b> · Canal: <b>${escapeHtml(s.channel)}</b>
                </div>
              </div>
              <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                <div style="text-align:center;padding:6px 12px;border-radius:10px;background:var(--brand-tint)">
                  <small style="display:block;font-size:10px;font-weight:700;color:var(--text-muted)">GABARITO QA</small>
                  <b style="font-family:'Archivo Black',sans-serif;font-size:19px;color:var(--sidebar-bg)">${s.golden_score}</b>
                </div>
                <div style="text-align:center;padding:6px 12px;border-radius:10px;background:${s.match_pct >= 85 ? 'var(--success-bg)' : 'var(--warning-bg)'}">
                  <small style="display:block;font-size:10px;font-weight:700;color:var(--text-muted)">MATCH (±${s.tolerance_pts})</small>
                  <b style="font-family:'Archivo Black',sans-serif;font-size:19px;color:${s.match_pct >= 85 ? 'var(--success)' : 'var(--warning)'}">${s.match_pct}%</b>
                </div>
              </div>
            </div>

            <!-- EXPLICAÇÃO CLARA DENTRO DO CARD (OBJETIVO + CASO + CLASSIFICAÇÃO CRM) -->
            <div style="padding:10px 12px;border-radius:10px;background:var(--bg);border:1px solid var(--border);margin-bottom:10px;font-size:12px;line-height:1.5">
              <div style="color:var(--brand-dark);font-weight:700;margin-bottom:3px">📌 Do que se trata esta calibração: <span style="font-weight:500;color:var(--text-muted)">${escapeHtml(modelExplain)}</span></div>
              <div style="margin-bottom:4px"><b>Resumo do Caso:</b> ${escapeHtml(s.contact_description || 'Contato selecionado para calibração de critérios e alinhamento da régua QA.')}</div>
              <div style="display:flex;gap:12px;flex-wrap:wrap;color:var(--text-muted);font-size:11.5px">
                <span><b>Classificação CRM (Gabarito):</b> ${escapeHtml(s.golden_tabulation_ok || 'Sim · Classificado Corretamente')}</span>
                <span><b>Pilar Oficial:</b> ${escapeHtml(s.golden_pillar || 'Sem Desvio (Conforme)')}</span>
                ${s.tabulation_match_pct !== null && s.tabulation_match_pct !== undefined ? `<span><b>Match CRM:</b> <b style="color:var(--brand-dark)">${s.tabulation_match_pct}%</b></span>` : ''}
                ${s.pillar_match_pct !== null && s.pillar_match_pct !== undefined ? `<span><b>Match Pilar:</b> <b style="color:var(--brand-dark)">${s.pillar_match_pct}%</b></span>` : ''}
              </div>
              ${s.meeting_minutes ? `<div style="margin-top:4px;padding-top:4px;border-top:1px dashed var(--border);color:var(--text-main)"><b>Síntese / Consenso:</b> ${escapeHtml(s.meeting_minutes)}</div>` : ''}
            </div>

            <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px">
              ${(s.participants || []).map(p => {
                const cls = p.bias_type === 'match' ? 'badge-success' : (p.bias_type === 'lenient' ? 'badge-warning' : (p.bias_type === 'strict' ? 'badge-danger' : ''));
                return `<span class="badge ${cls}" title="${escapeHtml(p.bias_label)}">${escapeHtml(p.participant_name)}: <b>${p.score === null ? '••' : p.score}</b>${p.is_false_100 ? ' ⚠ Falso 100' : ''}</span>`;
              }).join('') || '<span style="font-size:12px;color:var(--text-muted)">Nenhum participante lançou nota ainda.</span>'}
            </div>
            <div style="display:flex;gap:8px;flex-wrap:wrap">
              <button class="btn btn-sm" onclick="openCalibrationRoom('${escapeHtml(s.session_id)}')">Abrir Sala · Áudio/Chat, Evidência &amp; Heatmap (${s.participant_count})</button>
              <button class="btn btn-sm btn-secondary" onclick="openSubmitCalScoreModal('${escapeHtml(s.session_id)}')">✍ Lançar Avaliação</button>
              ${canManage ? `<button class="btn btn-sm btn-ghost" onclick="runAiCalibrationBenchmark('${escapeHtml(s.session_id)}')">✨ Calibrar com IA Cajuí</button>` : ''}
              ${s.evaluation_id ? `<button class="btn btn-sm btn-ghost" onclick="openEvaluationDetail('${escapeHtml(s.evaluation_id)}')">🎧 Ver Contato Original</button>` : ''}
            </div>
          </div>`;
        }).join('') : '<div class="card"><p style="color:var(--text-muted)">Nenhuma sessão cadastrada neste modelo ainda.</p></div>'}
      </div>` : ''}

    ${tab === 'nota100' ? `
      <div class="card">
        <div class="card-header">
          <div>
            <h2>Auditoria de Nota 100 (Contra-Monitoria / Detecção de Falso 100)</h2>
            <span style="font-size:12px;color:var(--text-muted)">Benchmark de operações de alto desempenho: reavalie notas 95–100 aplicadas por Supervisores e Monitores para combater viés de leniência ("Halo Effect") e levar casos reais à reunião semanal.</span>
          </div>
        </div>
        <div style="overflow-x:auto"><table>
          <thead><tr><th>Monitoria</th><th>Aplicada Por</th><th>Operador / Supervisão</th><th>Ficha · Canal</th><th>Nota Original</th><th>Ação QA</th></tr></thead>
          <tbody>
            ${(d.nota100_candidates || []).map(c => `<tr>
              <td><code style="font-size:11px">${escapeHtml(c.evaluation_id)}</code><br><small style="color:var(--text-muted)">${escapeHtml(String(c.created_at).slice(0, 16))}</small></td>
              <td><b>${escapeHtml(c.evaluator_name)}</b><br><span class="badge">${ROLE_LABELS[c.evaluator_role] || c.evaluator_role}</span></td>
              <td><b>${escapeHtml(c.agent_name)}</b><br><small style="color:var(--text-muted)">${escapeHtml(c.supervisor_name)}</small></td>
              <td>${escapeHtml(c.scorecard_name)}<br><small style="color:var(--text-muted)">${escapeHtml(c.channel)}</small></td>
              <td><span class="badge badge-success" style="font-size:13px">${c.final_score}</span></td>
              <td>
                <div style="display:flex;gap:6px;flex-wrap:wrap">
                  <button class="btn btn-sm btn-ghost" onclick="openEvaluationDetail('${escapeHtml(c.evaluation_id)}')">Ouvir / Ler</button>
                  ${canManage ? `<button class="btn btn-sm ${c.already_spot_checked ? 'btn-secondary' : ''}" onclick="openSpotCheck100Modal('${escapeHtml(c.evaluation_id)}','${escapeHtml(c.evaluator_name).replace(/'/g, "\\'")}','${escapeHtml(c.agent_name).replace(/'/g, "\\'")}',${c.final_score})">${c.already_spot_checked ? 'Re-auditar' : '🔍 Contra-Monitorar Nota 100'}</button>` : ''}
                </div>
              </td>
            </tr>`).join('') || '<tr><td colspan="6" style="text-align:center;color:var(--text-muted);padding:20px">Nenhuma monitoria com nota ≥ 95 registrada ainda.</td></tr>'}
          </tbody>
        </table></div>
      </div>` : ''}

    ${tab === 'leaderboard' ? `
      <div class="card">
        <div class="card-header">
          <div>
            <h2>Ranking de Alinhamento (Match %) &amp; Diagnóstico de Viés por Avaliador</h2>
            <span style="font-size:12px;color:var(--text-muted)">Identifica exatamente quem está calibrado (COPC ≥ 85%), quem aplica nota inflada (<b>Leniente / Mão Leve</b>) e quem penaliza além da KB (<b>Rigoroso / Mão Pesada</b>).</span>
          </div>
        </div>
        <div style="overflow-x:auto"><table>
          <thead><tr><th>Avaliador</th><th>Papel</th><th>Sessões</th><th>Match % (COPC ≥85%)</th><th>Match NCG %</th><th>Viés Médio (Δ)</th><th>Erro Médio (MAE)</th><th>Falsos 100</th><th>Perfil Diagnóstico</th></tr></thead>
          <tbody>
            ${(d.leaderboard || []).map(l => {
              const roleLbl = l.role === 'ai' ? 'IA Cajuí' : (l.role === 'client' ? 'Cliente / BPO' : (ROLE_LABELS[l.role] || l.role));
              const profCls = l.profile.includes('Calibrado') ? 'badge-success' : (l.profile.includes('Leniente') ? 'badge-warning' : 'badge-danger');
              return `<tr>
                <td><b>${escapeHtml(l.name)}</b></td>
                <td><span class="badge">${escapeHtml(roleLbl)}</span></td>
                <td>${l.sessions}</td>
                <td><span class="badge ${l.match_pct >= 85 ? 'badge-success' : (l.match_pct >= 65 ? 'badge-warning' : 'badge-danger')}">${l.match_pct}%</span></td>
                <td><b>${l.ncg_match_pct}%</b></td>
                <td style="font-weight:700;color:${l.avg_delta > 3 ? 'var(--warning)' : (l.avg_delta < -3 ? 'var(--danger)' : 'var(--success)')}">${l.avg_delta > 0 ? '+' : ''}${l.avg_delta} pts</td>
                <td>${l.mae} pts</td>
                <td>${l.false_100_cnt ? `<span class="badge badge-danger">${l.false_100_cnt}</span>` : '0'}</td>
                <td><span class="badge ${profCls}">${escapeHtml(l.profile)}</span></td>
              </tr>`;
            }).join('')}
          </tbody>
        </table></div>
      </div>` : ''}

    ${tab === 'schedule' ? `
      <div class="card">
        <div class="card-header">
          <div>
            <h2>Agenda Semanal de Calibrações (Cadência COPC)</h2>
            <span style="font-size:12px;color:var(--text-muted)">Encontros recorrentes entre Qualidade, Supervisão, Monitores, Cliente e Benchmark de IA.</span>
          </div>
        </div>
        <div class="cal-schedule-grid" style="margin-bottom:18px">
          ${(d.schedule || []).map(sc => `
            <div class="cal-sched-card">
              <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px">
                <span class="badge badge-voice">${escapeHtml(sc.weekday)} · ${escapeHtml(sc.time_slot)}</span>
                <span class="badge">${escapeHtml(sc.frequency)}</span>
              </div>
              <h3 style="font-size:14.5px;margin:4px 0">${escapeHtml(sc.title)}</h3>
              <div style="font-size:12px;color:var(--text-muted);margin-bottom:6px"><b>Modelo:</b> ${escapeHtml(sc.calibration_model)}</div>
              <div style="font-size:12px;color:var(--text-muted);margin-bottom:6px"><b>Participantes:</b> ${escapeHtml(sc.participants_desc)}</div>
              <div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px;font-size:11.5px;color:var(--brand-dark)">
                <span>Resp.: <b>${escapeHtml(sc.owner_name)}</b></span>
                ${canManage ? `<button class="btn btn-sm btn-ghost" style="color:var(--danger)" onclick="deleteCalibrationSchedule(${sc.schedule_id})">Remover</button>` : ''}
              </div>
            </div>`).join('')}
        </div>
        ${canManage ? `
          <div style="border-top:1px solid var(--border);padding-top:14px">
            <h3 style="font-size:14px;margin-bottom:10px">+ Agendar Novo Encontro Semanal de Calibração</h3>
            <div class="grid-3">
              <div class="field"><label>Título do Encontro</label><input id="schedTitle" placeholder="Ex: Calibração Retenção × Supervisores"></div>
              <div class="field"><label>Modelo</label><select id="schedModel">${CALIBRATION_MODELS.map(m => `<option value="${escapeHtml(m)}">${escapeHtml(m)}</option>`).join('')}</select></div>
              <div class="field"><label>Dia da Semana</label><select id="schedWeekday"><option>Segunda-feira</option><option selected>Terça-feira</option><option>Quarta-feira</option><option>Quinta-feira</option><option>Sexta-feira</option></select></div>
              <div class="field"><label>Horário</label><input id="schedTime" value="14:00 - 15:00"></div>
              <div class="field"><label>Frequência</label><select id="schedFreq"><option>Semanal</option><option>Quinzenal</option><option>Mensal</option></select></div>
              <div class="field"><label>Participantes</label><input id="schedParts" placeholder="Ex: Analista QA + Supervisores Voz"></div>
            </div>
            <button class="btn btn-sm" onclick="saveCalibrationSchedule()">Adicionar à Agenda Semanal</button>
          </div>` : ''}
      </div>` : ''}
  `;
}

function fileToBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const res = String(reader.result || '');
      resolve(res.includes(',') ? res.split(',')[1] : res);
    };
    reader.onerror = () => reject(new Error('Falha ao ler o arquivo selecionado.'));
    reader.readAsDataURL(file);
  });
}

const CAL_TAB_OPTIONS = [
  'Sim · Classificado Corretamente',
  'Não · Classificação Incorreta',
  'Não · Sem Classificação / Não Tabulado',
  'N/A · Falha Sistêmica / Improdutiva',
];

const CAL_PILLAR_OPTIONS = [
  'Sem Desvio (Conforme)',
  'Comportamento (Behavior)',
  'Conhecimento (Knowledge)',
  'Processo & Regra de Negócio',
  'Ferramenta',
  'Cliente',
  'Erro Grave / Regulatório (NCG)',
];

function renderCalTranscriptBubbles(rawText) {
  const turns = parseTranscriptTurns(rawText || '');
  if (!turns.length) {
    return '<div style="padding:14px;color:var(--text-muted);font-size:12px">Nenhuma transcrição/conversa anexada ainda. Use o botão acima para anexar áudio ou chat.</div>';
  }
  return turns.map(t => {
    const sp = (t.speaker || '').toLowerCase();
    const cls = sp.includes('sistema') ? 'system' : (sp.includes('operador') ? 'agent' : 'customer');
    return `<div class="bubble ${cls}"><small>${escapeHtml(t.ts)} · ${escapeHtml(t.speaker)}</small>${escapeHtml(t.text)}</div>`;
  }).join('');
}

function renderCalEvidencePreview(url) {
  if (!url) {
    return '<div style="padding:10px;border:1px dashed var(--border);border-radius:9px;color:var(--text-muted);font-size:11.5px;text-align:center">Nenhum print/arquivo sistêmico anexado ainda.</div>';
  }
  if (/\.(png|jpe?g|webp|gif)$/i.test(url)) {
    return `<a href="${escapeHtml(url)}" target="_blank" title="Abrir evidência sistêmica em tamanho real"><img src="${escapeHtml(url)}" alt="Evidência Sistêmica" style="max-width:100%;max-height:175px;border-radius:9px;border:1px solid var(--border);display:block;object-fit:contain;background:#0e1716"></a>`;
  }
  return `<a href="${escapeHtml(url)}" target="_blank" class="btn btn-sm btn-secondary">📎 Abrir Evidência Sistêmica (${escapeHtml(url.split('/').pop())})</a>`;
}

function openCalibrationRoom(sessionId) {
  const s = (state.calibrationData?.sessions || []).find(x => x.session_id === sessionId);
  if (!s) return;
  const canManage = hasPermission('manage_users');
  const parts = s.participants || [];
  const hm = s.item_heatmap || [];
  const isAudio = s.media_type === 'audio' || /\.(wav|mp3|webm|m4a|ogg)$/i.test(s.media_url || '');

  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:14px;flex-wrap:wrap">
      <div>
        <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:4px">
          <span class="badge badge-voice">${escapeHtml(s.calibration_model)}</span>
          <span class="badge">${escapeHtml(s.session_id)}</span>
          <span class="badge ${s.match_pct >= 85 ? 'badge-success' : 'badge-warning'}">Match Nota: ${s.match_pct}% (COPC ≥ 85%)</span>
          ${s.tabulation_match_pct !== null && s.tabulation_match_pct !== undefined ? `<span class="badge ${s.tabulation_match_pct >= 85 ? 'badge-success' : 'badge-warning'}">Match Classificação CRM: ${s.tabulation_match_pct}%</span>` : ''}
          ${s.pillar_match_pct !== null && s.pillar_match_pct !== undefined ? `<span class="badge">Match Pilar: ${s.pillar_match_pct}%</span>` : ''}
          <span class="badge">Desvio Padrão: ${s.stddev} · Amplitude: ${s.spread} pts</span>
        </div>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:18px">${escapeHtml(s.title)}</h2>
        <div style="font-size:12px;color:var(--text-muted)">
          Ficha: <b>${escapeHtml(s.scorecard_name)}</b> · Canal: <b>${escapeHtml(s.channel)}</b> · Operador: <b>${escapeHtml(s.agent_name)}</b> · Protocolo: <b>${escapeHtml(s.protocol || '—')}</b><br>
          Gabarito Oficial (Master): <b>${s.golden_score} pts</b> ${s.golden_ncg ? `(<span style="color:var(--danger)">NCG ${escapeHtml(s.golden_ncg_code)}</span>)` : '(Sem NCG)'} · Tolerância: ±${s.tolerance_pts} pts · Classificação CRM: <b>${escapeHtml(s.golden_tabulation_ok || '—')}</b> · Pilar: <b>${escapeHtml(s.golden_pillar || '—')}</b>
        </div>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button class="btn btn-sm btn-secondary" onclick="openSubmitCalScoreModal('${escapeHtml(s.session_id)}')">✍ Lançar Minha Avaliação</button>
        ${canManage ? `<button class="btn btn-sm btn-ghost" onclick="runAiCalibrationBenchmark('${escapeHtml(s.session_id)}')">✨ Rodar IA Cajuí</button>` : ''}
        <button class="btn btn-sm btn-ghost" onclick="closeModal()">Fechar</button>
      </div>
    </div>

    <!-- 0. CONTATO ANEXADO (VOZ / CHAT), DESCRIÇÃO & EVIDÊNCIA SISTÊMICA -->
    <div class="grid-2" style="margin-bottom:16px">
      <div style="border:1px solid var(--border);border-radius:12px;padding:12px;background:var(--bg)">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap">
          <h3 style="font-size:13px;margin:0">🎧 Contato da Calibração (${isAudio ? 'Voz / Áudio' : 'Chat / Digital'})</h3>
          ${canManage ? `<label class="btn btn-sm btn-ghost" style="cursor:pointer;margin:0">📎 Anexar/Trocar Áudio ou Chat<input type="file" accept=".wav,.mp3,.webm,.m4a,.ogg,.txt,.json" style="display:none" onchange="uploadCalRoomMedia('${escapeHtml(s.session_id)}',this.files[0])"></label>` : ''}
        </div>
        <div style="font-size:12px;padding:8px 10px;border-radius:8px;background:var(--brand-tint);margin-bottom:8px">
          <b>Descrição do Contato / Caso:</b> ${escapeHtml(s.contact_description || 'Sem descrição registrada.')}
        </div>
        ${isAudio && s.media_url ? `
          <div style="background:#162221;border-radius:10px;padding:8px 10px;margin-bottom:8px">
            <audio id="calRoomAudio" controls src="${escapeHtml(s.media_url)}" style="width:100%;height:34px"></audio>
            <div style="display:flex;gap:5px;margin-top:4px;align-items:center;font-size:11px;color:#A8DDD7">
              <span>Velocidade:</span>
              ${[1, 1.25, 1.5, 2].map(v => `<button type="button" class="btn btn-sm" style="padding:2px 7px;font-size:10.5px;background:rgba(255,255,255,.12);color:#fff" onclick="document.getElementById('calRoomAudio').playbackRate=${v}">${v}x</button>`).join('')}
            </div>
          </div>` : ''}
        <div class="chat-stream" style="max-height:210px;overflow-y:auto;border:1px solid var(--border);border-radius:10px;padding:8px;background:#fff">
          ${renderCalTranscriptBubbles(s.transcript)}
        </div>
      </div>

      <div style="border:1px solid var(--border);border-radius:12px;padding:12px;background:var(--bg)">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap">
          <h3 style="font-size:13px;margin:0">🖥 Evidência Sistêmica &amp; Classificação no CRM</h3>
          ${canManage ? `<label class="btn btn-sm btn-ghost" style="cursor:pointer;margin:0">🖼 Anexar Print / PDF CRM<input type="file" accept=".png,.jpg,.jpeg,.webp,.pdf,.txt" style="display:none" onchange="uploadCalRoomEvidence('${escapeHtml(s.session_id)}',this.files[0])"></label>` : ''}
        </div>
        <div style="display:grid;gap:6px;margin-bottom:10px;font-size:12px">
          <div style="padding:8px 10px;border-radius:8px;background:${String(s.golden_tabulation_ok || '').startsWith('Sim') ? 'var(--success-bg)' : 'var(--warning-bg)'}">
            <b>Houve Classificação de Contato (Gabarito):</b> ${escapeHtml(s.golden_tabulation_ok || 'Não informado')}
          </div>
          <div style="padding:8px 10px;border-radius:8px;background:var(--brand-tint)">
            <b>Pilar Oficial (Gabarito):</b> ${escapeHtml(s.golden_pillar || 'Sem Desvio (Conforme)')}
          </div>
          <div style="padding:8px 10px;border-radius:8px;border:1px solid var(--border);background:#fff">
            <b>Registro / Evidência Sistêmica (Salesforce / IXC / Zabbix):</b><br>
            <span style="color:var(--text-muted)">${escapeHtml(s.system_evidence_note || 'Sem observação sistêmica registrada.')}</span>
          </div>
        </div>
        ${renderCalEvidencePreview(s.system_evidence_url)}
      </div>
    </div>

    <!-- 1. PARTICIPANTS MATCH, CLASSIFICATION & BIAS TABLE -->
    <div style="margin-bottom:16px">
      <h3 style="font-size:13.5px;margin-bottom:8px">1. Comparativo por Participante (Nota · NCG · Classificação CRM · Pilar · Viés)</h3>
      <div style="overflow-x:auto"><table>
        <thead><tr><th>Participante</th><th>Papel</th><th>Nota</th><th>Δ</th><th>NCG</th><th>Classificação CRM</th><th>Pilar</th><th>Diagnóstico de Viés</th><th>Observação</th></tr></thead>
        <tbody>
          ${parts.map(p => {
            const roleLbl = p.participant_role === 'ai' ? 'IA Cajuí' : (p.participant_role === 'client' ? 'Cliente/BPO' : (ROLE_LABELS[p.participant_role] || p.participant_role));
            const bCls = p.bias_type === 'match' ? 'badge-success' : (p.bias_type === 'lenient' ? 'badge-warning' : (p.bias_type === 'strict' ? 'badge-danger' : ''));
            const tabBadge = p.tabulation_ok ? `<span class="badge ${p.tabulation_match === true ? 'badge-success' : (p.tabulation_match === false ? 'badge-danger' : '')}">${p.tabulation_match === true ? '✓ ' : (p.tabulation_match === false ? '✗ ' : '')}${escapeHtml(p.tabulation_ok.slice(0, 22))}</span>` : '<span style="color:var(--text-muted)">—</span>';
            const pilBadge = p.root_cause_pillar ? `<span class="badge ${p.pillar_match === true ? 'badge-success' : (p.pillar_match === false ? 'badge-warning' : '')}">${p.pillar_match === true ? '✓ ' : (p.pillar_match === false ? '✗ ' : '')}${escapeHtml(p.root_cause_pillar.slice(0, 18))}</span>` : '<span style="color:var(--text-muted)">—</span>';
            return `<tr>
              <td><b>${escapeHtml(p.participant_name)}</b></td>
              <td><span class="badge">${escapeHtml(roleLbl)}</span></td>
              <td><b>${p.score === null ? '🙈 Cego' : p.score}</b></td>
              <td style="font-weight:700">${p.delta === null ? '—' : `${p.delta > 0 ? '+' : ''}${p.delta}`}</td>
              <td>${p.has_ncg ? `<span class="badge badge-danger">${escapeHtml(p.ncg_code || 'NCG')}</span>` : 'Não'}</td>
              <td>${tabBadge}</td>
              <td>${pilBadge}</td>
              <td><span class="badge ${bCls}">${escapeHtml(p.bias_label)}</span>${p.is_false_100 ? ' <span class="badge badge-danger">Falso 100!</span>' : ''}</td>
              <td style="font-size:11.5px;color:var(--text-muted)">${escapeHtml(p.notes || '—')}</td>
            </tr>`;
          }).join('') || '<tr><td colspan="9" style="text-align:center;color:var(--text-muted)">Nenhum participante submeteu avaliação ainda.</td></tr>'}
        </tbody>
      </table></div>
    </div>

    <!-- 2. ITEM-BY-ITEM HEATMAP -->
    ${hm.length && parts.length && !s.blind_hidden_for_user ? `
      <div style="margin-bottom:16px">
        <h3 style="font-size:13.5px;margin-bottom:8px">2. Matriz de Concordância por Critério (Heatmap Item × Avaliador)</h3>
        <div style="overflow-x:auto"><table>
          <thead><tr><th>Critério da Ficha</th><th>Gabarito QA</th><th>Match Item</th>${parts.map(p => `<th style="text-align:center">${escapeHtml(p.participant_name.split(' ')[0])}</th>`).join('')}</tr></thead>
          <tbody>
            ${hm.map(row => `<tr>
              <td style="font-size:12px"><b>${escapeHtml(row.id)}</b> · ${escapeHtml(row.label)}</td>
              <td><span class="badge badge-voice">${escapeHtml(row.golden_answer)}</span></td>
              <td>${row.item_match_pct !== null ? `<span class="badge ${row.item_match_pct >= 85 ? 'badge-success' : 'badge-danger'}">${row.item_match_pct}%</span>` : '—'}</td>
              ${row.cells.map(c => `<td><div class="cal-heatmap-cell ${c.match === true ? 'cal-hm-hit' : (c.match === false ? 'cal-hm-miss' : 'cal-hm-na')}" title="${escapeHtml(c.participant)}: ${escapeHtml(c.answer)}">${c.match === true ? '✓' : (c.match === false ? '✗' : '—')} ${escapeHtml(c.answer.slice(0, 8))}</div></td>`).join('')}
            </tr>`).join('')}
          </tbody>
        </table></div>
      </div>` : ''}

    <!-- 3. EDIT CONTACT CONTEXT, SYSTEMIC CLASSIFICATION, MINUTES & ACTION PLAN -->
    <div style="border-top:1px solid var(--border);padding-top:14px">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap">
        <h3 style="font-size:13.5px;margin:0">3. Gabarito Oficial, Classificação Sistêmica, Ata &amp; Consenso</h3>
        ${canManage ? `<button type="button" class="btn btn-ai btn-sm" onclick="aiFillCalibrationRoomMinutes('${escapeHtml(s.session_id)}')">✨ Gerar Ata, Plano &amp; Descrição com IA</button>` : ''}
      </div>
      <div class="grid-3" style="margin-bottom:8px">
        <div class="field"><label>Status da Sessão</label><select id="calEditStatus" ${canManage ? '' : 'disabled'}>
          <option ${s.status === 'Aberta' ? 'selected' : ''}>Aberta</option>
          <option ${s.status === 'Em Reunião' ? 'selected' : ''}>Em Reunião</option>
          <option ${s.status === 'Encerrada' ? 'selected' : ''}>Encerrada</option>
        </select></div>
        <div class="field"><label>Visibilidade (Modo Cego)</label><select id="calEditBlind" ${canManage ? '' : 'disabled'}>
          <option value="1" ${s.blind_mode ? 'selected' : ''}>Modo Cego (oculta notas até submissão)</option>
          <option value="0" ${!s.blind_mode ? 'selected' : ''}>Notas Reveladas (reunião aberta)</option>
        </select></div>
        <div class="field"><label>Gabarito Oficial (Nota)</label><input id="calEditGolden" type="number" min="0" max="100" value="${s.golden_score}" ${canManage ? '' : 'readonly'}></div>
        <div class="field"><label>Classificação de Contato no CRM (Gabarito)</label><select id="calEditTabOk" ${canManage ? '' : 'disabled'}>
          ${CAL_TAB_OPTIONS.map(o => `<option value="${escapeHtml(o)}" ${s.golden_tabulation_ok === o ? 'selected' : ''}>${escapeHtml(o)}</option>`).join('')}
        </select></div>
        <div class="field"><label>Pilar de Causa Raiz (Gabarito)</label><select id="calEditPillar" ${canManage ? '' : 'disabled'}>
          ${CAL_PILLAR_OPTIONS.map(o => `<option value="${escapeHtml(o)}" ${s.golden_pillar === o ? 'selected' : ''}>${escapeHtml(o)}</option>`).join('')}
        </select></div>
        <div class="field"><label>Descrição / Evidência Sistêmica</label><input id="calEditSysNote" value="${escapeHtml(s.system_evidence_note || '')}" ${canManage ? '' : 'readonly'}></div>
      </div>
      <div class="field"><label>Descrição do Contato / Contexto do Caso</label><textarea id="calEditDesc" rows="2" ${canManage ? '' : 'readonly'}>${escapeHtml(s.contact_description || '')}</textarea></div>
      <div class="grid-2">
        <div class="field"><label>Ata / Consenso Definido</label><textarea id="calEditMinutes" rows="2" ${canManage ? '' : 'readonly'}>${escapeHtml(s.meeting_minutes || '')}</textarea></div>
        <div class="field"><label>Plano de Ação / Reciclagem</label><textarea id="calEditAction" rows="2" ${canManage ? '' : 'readonly'}>${escapeHtml(s.action_plan || '')}</textarea></div>
      </div>
      ${canManage ? `
        <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:6px">
          <button class="btn btn-sm" onclick="saveCalibrationRoomUpdates('${escapeHtml(s.session_id)}')">Salvar Gabarito, Evidência &amp; Ata</button>
          <button class="btn btn-sm btn-secondary" onclick="promoteCalibrationToAiRule('${escapeHtml(s.session_id)}')">✨ Promover Consenso para Regra da IA</button>
        </div>` : ''}
    </div>`;
  document.getElementById('detailModal').classList.remove('hidden');
}

async function uploadCalRoomMedia(sessionId, file) {
  if (!file) return;
  setGlobalBusyOverlay(true, `Anexando e transcrevendo "${file.name}" para a calibração...`, 'Aguarde — áudio real será transcrito automaticamente');
  try {
    const b64 = await fileToBase64(file);
    const up = await apiRequest('/api/media/upload', {
      method: 'POST',
      body: JSON.stringify({ filename: file.name, content_base64: b64, skip_ai_analysis: true }),
    });
    await apiRequest(`/api/calibrations/${sessionId}/update`, {
      method: 'POST',
      body: JSON.stringify({ media_url: up.media_url, media_type: up.media_type, transcript: up.transcript }),
    });
    setGlobalBusyOverlay(false);
    playNotificationBeep('upload_done');
    showToast(`Contato "${file.name}" anexado à sala de calibração!`);
    await renderCalibrationView(false);
    openCalibrationRoom(sessionId);
  } catch (err) {
    setGlobalBusyOverlay(false);
    showToast(err.message);
  }
}

async function uploadCalRoomEvidence(sessionId, file) {
  if (!file) return;
  try {
    const b64 = await fileToBase64(file);
    const up = await apiRequest('/api/calibrations/upload-evidence', {
      method: 'POST',
      body: JSON.stringify({ filename: file.name, content_base64: b64 }),
    });
    await apiRequest(`/api/calibrations/${sessionId}/update`, {
      method: 'POST',
      body: JSON.stringify({ system_evidence_url: up.url }),
    });
    playNotificationBeep('upload_done');
    showToast(`Evidência sistêmica "${file.name}" anexada!`);
    await renderCalibrationView(false);
    openCalibrationRoom(sessionId);
  } catch (err) { showToast(err.message); }
}

const calDraft = { media_url: '', media_type: 'audio', system_evidence_url: '', golden_items: [] };

function recalcCalDraftScore(prefix = 'newCal') {
  const sels = Array.from(document.querySelectorAll(`.${prefix}-item-ans`));
  let maxW = 0, earned = 0, hasNcg = false, ncgCode = '';
  for (const sel of sels) {
    const crit = sel.dataset.critical === '1';
    const w = Number(sel.dataset.weight || 0);
    const ans = sel.value;
    if (crit) {
      if (ans === 'NCG') { hasNcg = true; ncgCode = sel.dataset.ncg || 'NCG'; }
    } else if (ans !== 'N/A') {
      maxW += w;
      if (ans === 'Conforme') earned += w;
      else if (ans === 'Parcial') earned += w * 0.5;
    }
  }
  const score = hasNcg ? 0 : (maxW > 0 ? Math.round((earned / maxW) * 100) : 100);
  const scInp = document.getElementById(prefix === 'newCal' ? 'newCalGolden' : 'calPartScore');
  const ncgSel = document.getElementById(prefix === 'newCal' ? 'newCalNcg' : 'calPartNcg');
  if (scInp) scInp.value = score;
  if (ncgSel) ncgSel.value = hasNcg ? '1' : '0';
  return { score, hasNcg, ncgCode };
}

function renderNewCalGoldenItems(scorecardId, presetAnswers = null) {
  const sc = (state.scorecards || []).find(x => x.scorecard_id === scorecardId) || state.scorecards[0];
  const box = document.getElementById('newCalGoldenItemsBox');
  if (!box || !sc) return;
  const flat = [];
  (sc.sections || []).forEach(sec => (sec.items || []).forEach(it => flat.push(it)));
  box.innerHTML = flat.map(it => {
    const ans = (presetAnswers && presetAnswers[it.id]) || 'Conforme';
    const opts = it.critical ? ['Conforme', 'NCG', 'N/A'] : ['Conforme', 'Parcial', 'Não conforme', 'N/A'];
    return `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:5px 8px;border:1px solid var(--border);border-radius:8px;margin-bottom:4px;font-size:11.5px">
      <span><b>${escapeHtml(it.code || it.id)}</b> · ${escapeHtml(it.label)} <small style="color:var(--text-muted)">(${it.critical ? `NCG ${it.ncg_code || ''}` : `${it.weight} pts`})</small></span>
      <select class="newCal-item-ans" data-id="${escapeHtml(it.id)}" data-code="${escapeHtml(it.code || '')}" data-label="${escapeHtml(it.label)}" data-weight="${it.weight || 0}" data-critical="${it.critical ? '1' : '0'}" data-ncg="${escapeHtml(it.ncg_code || '')}" onchange="recalcCalDraftScore('newCal')" style="padding:3px 7px;border-radius:6px;border:1px solid var(--border);font-size:11.5px">
        ${opts.map(o => `<option value="${o}" ${o === ans ? 'selected' : ''}>${o === 'NCG' ? 'NCG (Zera)' : o}</option>`).join('')}
      </select>
    </div>`;
  }).join('');
  recalcCalDraftScore('newCal');
}

function openNewCalibrationModal() {
  calDraft.media_url = '';
  calDraft.media_type = 'audio';
  calDraft.system_evidence_url = '';
  const evals = state.calibrationData?.recent_evaluations || [];
  const scs = state.scorecards || [];
  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px">
      <div>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:17px">Nova Sessão de Calibração QA (Completa · Voz/Chat + Evidência Sistêmica)</h2>
        <span style="font-size:12px;color:var(--text-muted)">Anexe áudio ou chat — a IA preenche descrição, evidência sistêmica, classificação CRM, pilar e gabarito automaticamente!</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button type="button" class="btn btn-ai btn-sm" onclick="aiFillNewCalibrationForm()">✨ Preencher Tudo com IA</button>
        <button class="btn btn-ghost btn-sm" onclick="closeModal()">Fechar</button>
      </div>
    </div>

    <div class="grid-3">
      <div class="field"><label>Modelo de Calibração</label><select id="newCalModel">${CALIBRATION_MODELS.map(m => `<option value="${escapeHtml(m)}">${escapeHtml(m)}</option>`).join('')}</select></div>
      <div class="field"><label>Ficha de Monitoria (Critérios do Gabarito)</label><select id="newCalScorecard" onchange="renderNewCalGoldenItems(this.value)">
        ${scs.map(sc => `<option value="${escapeHtml(sc.scorecard_id)}">${escapeHtml(sc.name)}</option>`).join('')}
      </select></div>
      <div class="field"><label>Canal do Contato</label><select id="newCalChannel"><option>Voz</option><option>WhatsApp</option><option>Chat (site e app)</option><option>Bot Caju</option><option>Público</option><option>Órgãos</option></select></div>
    </div>

    <div class="grid-2">
      <div class="field"><label>Puxar de Monitoria Existente (opcional — preenche áudio/chat e ficha)</label><select id="newCalEval" onchange="prefillCalFromEval(this.value)">
        <option value="">Ou anexe um áudio/chat novo abaixo...</option>
        ${evals.map(e => `<option value="${escapeHtml(e.evaluation_id)}">${escapeHtml(e.evaluation_id)} · ${escapeHtml(e.agent_name)} (${e.final_score} pts · ${escapeHtml(e.channel)})</option>`).join('')}
      </select></div>
      <div class="field"><label>Título da Sessão</label><input id="newCalTitle" placeholder="Ex: Calibração Semanal · Ficha Retenção × Supervisores"></div>
    </div>

    <!-- ANEXO DO CONTATO (VOZ / CHAT) + DESCRIÇÃO -->
    <div style="border:1px solid var(--border);border-radius:11px;padding:11px;margin-bottom:12px;background:var(--bg)">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap">
        <strong style="font-size:12.5px">1. Contato da Calibração (Anexar Áudio Voz ou Chat + Descrição)</strong>
        <label class="btn btn-sm btn-secondary" style="cursor:pointer;margin:0">
          🎧 Anexar Áudio (.wav/.mp3/.webm) ou Chat (.txt/.json)
          <input type="file" accept=".wav,.mp3,.webm,.m4a,.ogg,.txt,.json" style="display:none" onchange="handleNewCalMediaUpload(this.files[0])">
        </label>
      </div>
      <div id="newCalMediaStatus" style="font-size:11.5px;color:var(--text-muted);margin-bottom:8px">Nenhum arquivo anexado ainda (selecione uma monitoria acima ou clique em Anexar Áudio/Chat).</div>
      <div class="grid-2">
        <div class="field" style="margin:0"><label>Descrição do Contato / Contexto do Caso</label><textarea id="newCalDesc" rows="3" placeholder="Descreva o cenário do contato (ex.: cliente ligou pedindo religue com 6 meses de atraso, ou contestação de cobrança via WhatsApp)..."></textarea></div>
        <div class="field" style="margin:0"><label>Transcrição / Conversa do Contato (Voz ou Chat)</label><textarea id="newCalTranscript" rows="3" placeholder="[00:00] Operador: ... (preenchido automaticamente ao subir áudio/chat ou cole aqui)"></textarea></div>
      </div>
    </div>

    <!-- EVIDÊNCIA SISTÊMICA & CLASSIFICAÇÃO DO CONTATO -->
    <div style="border:1px solid var(--border);border-radius:11px;padding:11px;margin-bottom:12px;background:var(--bg)">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;flex-wrap:wrap">
        <strong style="font-size:12.5px">2. Evidência Sistêmica &amp; Classificação de Contato (CRM / IXC / Zabbix)</strong>
        <label class="btn btn-sm btn-ghost" style="cursor:pointer;margin:0">
          🖼 Anexar Print / PDF de Evidência Sistêmica
          <input type="file" accept=".png,.jpg,.jpeg,.webp,.pdf,.txt" style="display:none" onchange="handleNewCalEvidenceUpload(this.files[0])">
        </label>
      </div>
      <div id="newCalEvidenceStatus" style="font-size:11.5px;color:var(--text-muted);margin-bottom:8px">Opcional: anexe print do Salesforce, IXC, Zabbix ou Genesys comprovando se houve tabulação/classificação.</div>
      <div class="grid-3">
        <div class="field" style="margin:0"><label>Houve Classificação / Tabulação Correta?</label><select id="newCalTabOk">${CAL_TAB_OPTIONS.map(o => `<option value="${escapeHtml(o)}">${escapeHtml(o)}</option>`).join('')}</select></div>
        <div class="field" style="margin:0"><label>Pilar de Causa Raiz (Gabarito)</label><select id="newCalPillar">${CAL_PILLAR_OPTIONS.map(o => `<option value="${escapeHtml(o)}">${escapeHtml(o)}</option>`).join('')}</select></div>
        <div class="field" style="margin:0"><label>Protocolo / Operador</label><input id="newCalProtocol" placeholder="Protocolo (ex: 20261230...)"></div>
      </div>
      <div class="field" style="margin-top:8px;margin-bottom:0"><label>Descrição da Evidência Sistêmica (o que foi verificado no CRM/IXC/Zabbix)</label><input id="newCalSysNote" placeholder="Ex: No Salesforce o operador tabulou 'Resolvido', mas no IXC não abriu OS nem registrou protocolo."></div>
    </div>

    <!-- GABARITO OFICIAL POR CRITÉRIO -->
    <div style="border:1px solid var(--border);border-radius:11px;padding:11px;margin-bottom:12px">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;flex-wrap:wrap;gap:8px">
        <strong style="font-size:12.5px">3. Gabarito Oficial por Critério (calcula a Nota Gabarito automaticamente)</strong>
        <div style="display:flex;gap:8px;align-items:center;font-size:12px">
          <span>Nota Gabarito:</span><input id="newCalGolden" type="number" min="0" max="100" value="100" style="width:68px;padding:4px 6px;border-radius:7px;border:1.5px solid var(--brand-dark);font-weight:800">
          <select id="newCalNcg" style="padding:4px 6px;border-radius:7px;border:1px solid var(--border)"><option value="0">Sem NCG</option><option value="1">Com NCG (Zera)</option></select>
        </div>
      </div>
      <div id="newCalGoldenItemsBox" style="max-height:175px;overflow-y:auto"></div>
    </div>

    <div class="grid-3">
      <div class="field"><label>Tolerância COPC (± pts)</label><input id="newCalTol" type="number" min="0" max="15" value="5"></div>
      <div class="field"><label>Modo Cego (Blind)?</label><select id="newCalBlind"><option value="1" selected>Sim (recomendado COPC)</option><option value="0">Não (aberto)</option></select></div>
      <div class="field"><label>Agenda / Horário</label><input id="newCalSched" placeholder="Ex: Terça-feira · 14:00"></div>
    </div>
    <div style="display:flex;gap:8px;justify-content:flex-end;margin-top:8px">
      <button class="btn btn-ghost" onclick="closeModal()">Cancelar</button>
      <button class="btn" onclick="submitNewCalibration()">Criar Sessão de Calibração Completa</button>
    </div>`;
  document.getElementById('detailModal').classList.remove('hidden');
  if (scs.length) renderNewCalGoldenItems(scs[0].scorecard_id);
}

async function handleNewCalMediaUpload(file) {
  if (!file) return;
  const st = document.getElementById('newCalMediaStatus');
  if (st) st.innerHTML = `<span style="color:var(--brand-dark);font-weight:700">⏳ Carregando, transcrevendo e analisando "${escapeHtml(file.name)}" com IA...</span>`;
  try {
    const b64 = await fileToBase64(file);
    const scId = document.getElementById('newCalScorecard')?.value || 'SC-VOICE';
    const scObj = (state.scorecards || []).find(x => x.scorecard_id === scId);
    const scItems = scObj ? scObj.sections.flatMap(s => s.items) : [];
    const up = await apiRequest('/api/media/upload', {
      method: 'POST',
      body: JSON.stringify({ filename: file.name, content_base64: b64, skip_ai_analysis: false, scorecard_items: scItems }),
    });
    calDraft.media_url = up.media_url;
    calDraft.media_type = up.media_type;
    document.getElementById('newCalTranscript').value = up.transcript || '';
    if (up.media_type === 'audio') document.getElementById('newCalChannel').value = 'Voz';
    if (up.metadata?.channel) selectMatchingOption('newCalChannel', up.metadata.channel);
    if (up.metadata?.protocol && !document.getElementById('newCalProtocol').value) document.getElementById('newCalProtocol').value = up.metadata.protocol;
    if (up.ai_analysis) applyAiAnalysisToCalForm(up.ai_analysis, 'newCal');
    if (st) {
      st.innerHTML = up.media_type === 'audio'
        ? `<div style="color:var(--success);font-weight:700;margin-bottom:4px">✓ Áudio "${escapeHtml(file.name)}" transcrito e campos preenchidos pela IA (${escapeHtml(up.transcription_engine || 'STT')})</div><audio controls src="${escapeHtml(up.media_url)}" style="width:100%;height:32px"></audio>`
        : `<span style="color:var(--success);font-weight:700">✓ Chat "${escapeHtml(file.name)}" importado e campos preenchidos automaticamente pela IA!</span>`;
    }
    playNotificationBeep('upload_done');
  } catch (err) {
    if (st) st.innerHTML = `<span style="color:var(--danger)">Erro ao carregar contato: ${escapeHtml(err.message)}</span>`;
  }
}

function applyAiAnalysisToCalForm(ai, prefix = 'newCal') {
  if (!ai) return;
  const alerts = ai.critical_alerts || [];
  const sugItems = ai.suggested_items || [];
  const tabRaw = ai.suggested_tabulation || 'Correta';
  const tabVal = tabRaw === 'Correta' ? 'Sim · Classificado Corretamente' : (tabRaw === 'Ausente' ? 'Não · Sem Classificação / Não Tabulado' : 'Não · Classificação Incorreta');
  const pilVal = CAL_PILLAR_OPTIONS.includes(ai.suggested_pillar) ? ai.suggested_pillar : (alerts.length ? 'Erro Grave / Regulatório (NCG)' : 'Sem Desvio (Conforme)');

  if (prefix === 'newCal') {
    const titleEl = document.getElementById('newCalTitle');
    if (titleEl && !titleEl.value.trim()) titleEl.value = `Calibração · ${ai.detected_reason || 'Análise de Contato Real'}`;
    const descEl = document.getElementById('newCalDesc');
    if (descEl) descEl.value = `${ai.detected_reason ? ai.detected_reason + '. ' : ''}${ai.suggested_cause_comment || ai.suggested_improvements || ''}`.trim();
    const sysEl = document.getElementById('newCalSysNote');
    if (sysEl) sysEl.value = `Análise IA: Tabulação prevista = ${tabRaw} · Protocolo: ${ai.protocol || 'verificar no CRM'} · CSAT convidado: ${ai.suggested_csat_invited || '—'}.`;
    const tabEl = document.getElementById('newCalTabOk');
    if (tabEl) tabEl.value = tabVal;
    const pilEl = document.getElementById('newCalPillar');
    if (pilEl) pilEl.value = pilVal;
    if (ai.protocol && document.getElementById('newCalProtocol')) document.getElementById('newCalProtocol').value = ai.protocol;
  } else {
    const tabEl = document.getElementById('calPartTabOk');
    if (tabEl) tabEl.value = tabVal;
    const pilEl = document.getElementById('calPartPillar');
    if (pilEl) pilEl.value = pilVal;
    const noteEl = document.getElementById('calPartNotes');
    if (noteEl) noteEl.value = ai.suggested_cause_comment || ai.suggested_improvements || 'Avaliação sugerida pela IA Cajuí com base na transcrição e regras calibradas.';
  }

  // Mark matching criteria automatically!
  const sugMap = {};
  sugItems.forEach(x => { sugMap[x.id] = x.answer; });
  document.querySelectorAll(`.${prefix}-item-ans`).forEach(sel => {
    const ans = sugMap[sel.dataset.id];
    if (ans && [...sel.options].some(o => o.value === ans)) {
      sel.value = ans;
    } else {
      sel.value = 'Conforme';
    }
  });
  recalcCalDraftScore(prefix);
  if (alerts.length) {
    const scInp = document.getElementById(prefix === 'newCal' ? 'newCalGolden' : 'calPartScore');
    const ncgSel = document.getElementById(prefix === 'newCal' ? 'newCalNcg' : 'calPartNcg');
    if (scInp) scInp.value = 0;
    if (ncgSel) ncgSel.value = '1';
  }
}

async function aiFillNewCalibrationForm() {
  const tr = document.getElementById('newCalTranscript')?.value.trim();
  if (!tr) { showToast('Anexe um áudio/chat ou selecione uma monitoria primeiro para a IA preencher os campos.'); return; }
  const scId = document.getElementById('newCalScorecard')?.value || 'SC-VOICE';
  const scObj = (state.scorecards || []).find(x => x.scorecard_id === scId);
  const scItems = scObj ? scObj.sections.flatMap(s => s.items) : [];
  setGlobalBusyOverlay(true, 'IA preenchendo descrição, classificação CRM e gabarito...', 'Aplicando KB oficial e regras calibradas');
  try {
    const res = await apiRequest('/api/media/reanalyze', {
      method: 'POST',
      body: JSON.stringify({ transcript: tr, scorecard_items: scItems }),
    });
    setGlobalBusyOverlay(false);
    applyAiAnalysisToCalForm(res.ai_analysis, 'newCal');
    playNotificationBeep('upload_done');
    showToast('Todos os campos da calibração preenchidos pela IA! Revise livremente.');
  } catch (err) {
    setGlobalBusyOverlay(false);
    showToast(err.message);
  }
}

async function aiFillParticipantCalScore(sessionId) {
  const s = (state.calibrationData?.sessions || []).find(x => x.session_id === sessionId);
  if (!s || !s.transcript) { showToast('Esta sessão não possui transcrição anexada para a IA analisar.'); return; }
  setGlobalBusyOverlay(true, 'IA analisando o contato para sugerir sua avaliação...', 'Avaliando critérios, classificação CRM e pilar');
  try {
    const res = await apiRequest('/api/media/reanalyze', {
      method: 'POST',
      body: JSON.stringify({ transcript: s.transcript, scorecard_items: s.golden_items || [] }),
    });
    setGlobalBusyOverlay(false);
    applyAiAnalysisToCalForm(res.ai_analysis, 'calPart');
    playNotificationBeep('upload_done');
    showToast('Critérios, classificação CRM, pilar e justificativa sugeridos pela IA!');
  } catch (err) {
    setGlobalBusyOverlay(false);
    showToast(err.message);
  }
}

async function aiFillCalibrationRoomMinutes(sessionId) {
  const s = (state.calibrationData?.sessions || []).find(x => x.session_id === sessionId);
  if (!s) return;
  const parts = s.participants || [];
  const lenient = parts.filter(p => p.bias_type === 'lenient').map(p => `${p.participant_name} (${p.score})`);
  const strict = parts.filter(p => p.bias_type === 'strict').map(p => `${p.participant_name} (${p.score})`);
  const aligned = parts.filter(p => p.bias_type === 'match').map(p => p.participant_name);
  const weakItems = (s.item_heatmap || []).filter(r => r.item_match_pct !== null && r.item_match_pct < 85).map(r => `${r.id} (${r.item_match_pct}%)`);

  const draftMinutes = `Sessão ${s.calibration_model} com ${parts.length} participante(s) · Gabarito QA: ${s.golden_score} pts · Match Geral: ${s.match_pct}% (COPC ≥85%). `
    + (aligned.length ? `Alinhados: ${aligned.join(', ')}. ` : '')
    + (lenient.length ? `Viés leniente (mão leve): ${lenient.join(', ')}. ` : '')
    + (strict.length ? `Viés rigoroso (mão pesada): ${strict.join(', ')}. ` : '')
    + (weakItems.length ? `Critérios com maior divergência: ${weakItems.join(', ')}.` : 'Critérios dentro da margem de alinhamento.');

  const draftAction = lenient.length || strict.length
    ? `Reciclar critérios divergentes (${weakItems.join(', ') || 'interpretação de NCG e abertura'}) na próxima reunião semanal com ${[...lenient, ...strict].slice(0, 4).join(', ')} e validar classificação sistêmica no CRM (${s.golden_tabulation_ok}).`
    : `Manter a régua calibrada (Match ${s.match_pct}% ≥ 85% COPC) e compartilhar este caso como referência de alinhamento.`;

  if (document.getElementById('calEditMinutes')) document.getElementById('calEditMinutes').value = draftMinutes;
  if (document.getElementById('calEditAction')) document.getElementById('calEditAction').value = draftAction;
  if (document.getElementById('calEditDesc') && !document.getElementById('calEditDesc').value.trim()) {
    document.getElementById('calEditDesc').value = `Contato ${s.channel} (${s.scorecard_name}) avaliado em calibração ${s.calibration_model} com gabarito oficial ${s.golden_score} pts (${s.golden_pillar}).`;
  }
  playNotificationBeep('upload_done');
  showToast('Ata de reunião e Plano de Ação gerados automaticamente pela IA com base nas divergências reais!');
}

async function handleNewCalEvidenceUpload(file) {
  if (!file) return;
  const st = document.getElementById('newCalEvidenceStatus');
  if (st) st.innerHTML = `<span style="color:var(--brand-dark)">⏳ Enviando print/evidência "${escapeHtml(file.name)}"...</span>`;
  try {
    const b64 = await fileToBase64(file);
    const up = await apiRequest('/api/calibrations/upload-evidence', {
      method: 'POST',
      body: JSON.stringify({ filename: file.name, content_base64: b64 }),
    });
    calDraft.system_evidence_url = up.url;
    if (st) st.innerHTML = `<span style="color:var(--success);font-weight:700">✓ Evidência sistêmica "${escapeHtml(file.name)}" anexada!</span><div style="margin-top:6px">${renderCalEvidencePreview(up.url)}</div>`;
    playNotificationBeep('upload_done');
  } catch (err) {
    if (st) st.innerHTML = `<span style="color:var(--danger)">Erro: ${escapeHtml(err.message)}</span>`;
  }
}

function prefillCalFromEval(evalId) {
  const ev = (state.calibrationData?.recent_evaluations || []).find(e => e.evaluation_id === evalId);
  if (!ev) return;
  calDraft.media_url = ev.media_url || '';
  calDraft.media_type = ev.media_type || (ev.channel === 'Voz' ? 'audio' : 'chat');
  if (ev.scorecard_id) {
    document.getElementById('newCalScorecard').value = ev.scorecard_id;
    renderNewCalGoldenItems(ev.scorecard_id);
  }
  if (ev.channel) selectMatchingOption('newCalChannel', ev.channel);
  document.getElementById('newCalGolden').value = ev.final_score;
  document.getElementById('newCalNcg').value = ev.is_zeroed_ncg ? '1' : '0';
  document.getElementById('newCalProtocol').value = ev.protocol || '';
  document.getElementById('newCalDesc').value = ev.cause_comment || `Contato ${ev.channel} do operador ${ev.agent_name} (${ev.scorecard_name}).`;
  document.getElementById('newCalTranscript').value = ev.transcript || '';
  document.getElementById('newCalSysNote').value = `Tabulação registrada na monitoria original: ${ev.tabulation_status || 'Correta'} · Protocolo ${ev.protocol || '—'}.`;
  if (ev.root_cause_pillar && CAL_PILLAR_OPTIONS.includes(ev.root_cause_pillar)) document.getElementById('newCalPillar').value = ev.root_cause_pillar;
  const st = document.getElementById('newCalMediaStatus');
  if (st && ev.media_url) {
    st.innerHTML = calDraft.media_type === 'audio'
      ? `<span style="color:var(--success);font-weight:700">✓ Áudio herdado de ${escapeHtml(ev.evaluation_id)}</span><audio controls src="${escapeHtml(ev.media_url)}" style="width:100%;height:32px;margin-top:4px"></audio>`
      : `<span style="color:var(--success);font-weight:700">✓ Chat e transcrição herdados de ${escapeHtml(ev.evaluation_id)}</span>`;
  }
  const titleEl = document.getElementById('newCalTitle');
  if (!titleEl.value) titleEl.value = `Calibração ${ev.scorecard_name} · ${ev.agent_name} (${ev.evaluation_id})`;
}

async function submitNewCalibration() {
  const scId = document.getElementById('newCalScorecard').value;
  const scObj = (state.scorecards || []).find(x => x.scorecard_id === scId);
  const gItems = Array.from(document.querySelectorAll('.newCal-item-ans')).map(sel => ({
    id: sel.dataset.id, code: sel.dataset.code, label: sel.dataset.label,
    weight: Number(sel.dataset.weight || 0), critical: sel.dataset.critical === '1',
    ncg_code: sel.dataset.ncg || '', answer: sel.value,
  }));
  try {
    await apiRequest('/api/calibrations', {
      method: 'POST',
      body: JSON.stringify({
        calibration_model: document.getElementById('newCalModel').value,
        evaluation_id: document.getElementById('newCalEval').value,
        scorecard_id: scId,
        scorecard_name: scObj ? scObj.name : scId,
        channel: document.getElementById('newCalChannel').value,
        protocol: document.getElementById('newCalProtocol').value.trim(),
        title: document.getElementById('newCalTitle').value.trim(),
        contact_description: document.getElementById('newCalDesc').value.trim(),
        media_url: calDraft.media_url,
        media_type: calDraft.media_type,
        transcript: document.getElementById('newCalTranscript').value.trim(),
        system_evidence_url: calDraft.system_evidence_url,
        system_evidence_note: document.getElementById('newCalSysNote').value.trim(),
        golden_tabulation_ok: document.getElementById('newCalTabOk').value,
        golden_pillar: document.getElementById('newCalPillar').value,
        golden_items: gItems,
        golden_score: Number(document.getElementById('newCalGolden').value || 0),
        tolerance_pts: Number(document.getElementById('newCalTol').value || 5),
        golden_ncg: document.getElementById('newCalNcg').value === '1',
        blind_mode: document.getElementById('newCalBlind').value === '1',
        scheduled_for: document.getElementById('newCalSched').value.trim(),
      }),
    });
    closeModal();
    playNotificationBeep('eval_submitted');
    showToast('Sessão de calibração criada com contato, evidência sistêmica e gabarito completo!');
    await renderCalibrationView(false);
  } catch (err) { showToast(err.message); }
}

function openSpotCheck100Modal(evalId, origEvaluator, agentName, origScore) {
  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">
      <h2 style="font-family:'Archivo Black',sans-serif;font-size:17px">🔍 Contra-Monitoria Nota 100 · ${escapeHtml(evalId)}</h2>
      <button class="btn btn-ghost btn-sm" onclick="closeModal()">Fechar</button>
    </div>
    <div style="padding:12px;border-radius:10px;background:var(--warning-bg);font-size:12.5px;margin-bottom:14px">
      Monitoria original aplicada por <b>${escapeHtml(origEvaluator)}</b> para <b>${escapeHtml(agentName)}</b> com nota <b>${origScore}</b>. A contra-monitoria herda automaticamente o áudio/chat e transcrição deste contato para auditar se houve <b>Falso 100 (Viés de Leniência)</b>.
    </div>
    <div class="grid-2">
      <div class="field"><label>Nota Real da Qualidade (Gabarito)</label><input id="spotRealScore" type="number" min="0" max="100" value="75"></div>
      <div class="field"><label>Houve NCG não sinalizada?</label><select id="spotRealNcg"><option value="0">Não</option><option value="1">Sim (deveria zerar por NCG)</option></select></div>
      <div class="field"><label>Houve Classificação Correta no CRM?</label><select id="spotTabOk">${CAL_TAB_OPTIONS.map(o => `<option value="${escapeHtml(o)}">${escapeHtml(o)}</option>`).join('')}</select></div>
      <div class="field"><label>Pilar Real (Gabarito QA)</label><select id="spotPillar">${CAL_PILLAR_OPTIONS.map(o => `<option value="${escapeHtml(o)}">${escapeHtml(o)}</option>`).join('')}</select></div>
      <div class="field" style="grid-column:1/-1"><label>Desvios &amp; Evidência Sistêmica da Contra-Monitoria</label><textarea id="spotNotes" rows="3" placeholder="Ex: Operador omitiu pesquisa CSAT e não registrou a tabulação no Salesforce, mas recebeu nota 100 na monitoria original."></textarea></div>
    </div>
    <div style="display:flex;gap:8px;justify-content:flex-end;margin-top:10px">
      <button class="btn btn-ghost" onclick="closeModal()">Cancelar</button>
      <button class="btn" onclick="submitSpotCheck100('${escapeHtml(evalId)}','${escapeHtml(agentName).replace(/'/g, "\\'")}')">Registrar Contra-Monitoria Nota 100</button>
    </div>`;
  document.getElementById('detailModal').classList.remove('hidden');
}

async function submitSpotCheck100(evalId, agentName) {
  const realScore = Number(document.getElementById('spotRealScore').value || 0);
  const realNcg = document.getElementById('spotRealNcg').value === '1';
  const notes = document.getElementById('spotNotes').value.trim();
  try {
    await apiRequest('/api/calibrations', {
      method: 'POST',
      body: JSON.stringify({
        calibration_model: 'Contra-Monitoria Nota 100 (Spot-Check)',
        evaluation_id: evalId,
        title: `Contra-Monitoria Nota 100 · ${agentName} (${evalId})`,
        golden_score: realNcg ? 0 : realScore,
        golden_ncg: realNcg,
        golden_tabulation_ok: document.getElementById('spotTabOk').value,
        golden_pillar: document.getElementById('spotPillar').value,
        system_evidence_note: notes,
        tolerance_pts: 5,
        blind_mode: false,
        scheduled_for: 'Quinta-feira · 10:00',
        meeting_minutes: notes,
        action_plan: realScore <= 85 ? 'Alinhar com avaliador original sobre Falso 100 (Viés de Leniência).' : 'Nota 100 validada pela Qualidade.',
      }),
    });
    closeModal();
    state.calibrationTab = 'sessions';
    playNotificationBeep('eval_submitted');
    showToast('Contra-Monitoria Nota 100 registrada com contato e evidência!');
    await renderCalibrationView(false);
  } catch (err) { showToast(err.message); }
}

function openSubmitCalScoreModal(sessionId) {
  const s = (state.calibrationData?.sessions || []).find(x => x.session_id === sessionId);
  if (!s) return;
  const gItems = s.golden_items || [];
  const isAudio = s.media_type === 'audio' || /\.(wav|mp3|webm|m4a|ogg)$/i.test(s.media_url || '');
  document.getElementById('detailModalBody').innerHTML = `
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;flex-wrap:wrap;gap:8px">
      <div>
        <h2 style="font-family:'Archivo Black',sans-serif;font-size:17px">✍ Avaliar Contato na Calibração · ${escapeHtml(s.session_id)}</h2>
        <span style="font-size:12px;color:var(--text-muted)">Ouça o áudio / leia o chat e confira a evidência sistêmica à esquerda antes de pontuar os critérios à direita.</span>
      </div>
      <div style="display:flex;gap:6px;flex-wrap:wrap">
        <button type="button" class="btn btn-ai btn-sm" onclick="aiFillParticipantCalScore('${escapeHtml(s.session_id)}')">✨ Preencher Avaliação com IA</button>
        <button class="btn btn-ghost btn-sm" onclick="closeModal()">Fechar</button>
      </div>
    </div>

    <div class="grid-2" style="align-items:start">
      <!-- LEFT: CONTACT AUDIO/CHAT + DESCRIPTION + SYSTEMIC EVIDENCE -->
      <div style="border:1px solid var(--border);border-radius:12px;padding:11px;background:var(--bg)">
        <div style="font-size:12px;padding:8px;border-radius:8px;background:var(--brand-tint);margin-bottom:8px">
          <b>Caso (${escapeHtml(s.channel)} · ${escapeHtml(s.scorecard_name)}):</b><br>${escapeHtml(s.contact_description || s.title)}
        </div>
        ${isAudio && s.media_url ? `<audio controls src="${escapeHtml(s.media_url)}" style="width:100%;height:34px;margin-bottom:8px"></audio>` : ''}
        <div class="chat-stream" style="max-height:220px;overflow-y:auto;border:1px solid var(--border);border-radius:9px;padding:8px;background:#fff;margin-bottom:10px">
          ${renderCalTranscriptBubbles(s.transcript)}
        </div>
        <div style="font-size:12px;padding:8px;border-radius:8px;border:1px solid var(--border);background:#fff;margin-bottom:8px">
          <b>Evidência Sistêmica (CRM / IXC / Zabbix):</b><br>
          <span style="color:var(--text-muted)">${escapeHtml(s.system_evidence_note || 'Sem observação sistêmica registrada.')}</span>
        </div>
        ${renderCalEvidencePreview(s.system_evidence_url)}
      </div>

      <!-- RIGHT: SCORING FORM (CRITERIA + SYSTEMIC CLASSIFICATION + PILLAR) -->
      <div>
        <div class="grid-2">
          <div class="field"><label>Nome do Participante</label><input id="calPartName" value="${escapeHtml(state.user?.full_name || '')}"></div>
          <div class="field"><label>Papel na Calibração</label><select id="calPartRole">
            <option value="supervisor" ${state.user?.role === 'supervisor' ? 'selected' : ''}>Supervisor de Operações</option>
            <option value="monitor" ${state.user?.role === 'monitor' ? 'selected' : ''}>Monitor de Qualidade</option>
            <option value="qa_analyst" ${state.user?.role === 'qa_analyst' ? 'selected' : ''}>Analista de Qualidade</option>
            <option value="client">Cliente / Diretoria BPO</option>
          </select></div>
          <div class="field"><label>Nota Calculada (0 a 100)</label><input id="calPartScore" type="number" min="0" max="100" value="100"></div>
          <div class="field"><label>Sinalizou NCG (Erro Grave)?</label><select id="calPartNcg"><option value="0">Não</option><option value="1">Sim (Zera)</option></select></div>
          <div class="field"><label>Houve Classificação de Contato no CRM?</label><select id="calPartTabOk">${CAL_TAB_OPTIONS.map(o => `<option value="${escapeHtml(o)}">${escapeHtml(o)}</option>`).join('')}</select></div>
          <div class="field"><label>Pilar de Causa Raiz</label><select id="calPartPillar">${CAL_PILLAR_OPTIONS.map(o => `<option value="${escapeHtml(o)}">${escapeHtml(o)}</option>`).join('')}</select></div>
        </div>
        ${gItems.length ? `
          <div style="margin:6px 0 10px;max-height:190px;overflow-y:auto">
            <label style="font-size:11px;font-weight:700;color:var(--text-muted);text-transform:uppercase;display:block;margin-bottom:5px">Critérios da Ficha (calcula nota e alimenta Heatmap)</label>
            ${gItems.map(gi => {
              const opts = gi.critical ? ['Conforme', 'NCG', 'N/A'] : ['Conforme', 'Parcial', 'Não conforme', 'N/A'];
              return `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;padding:5px 7px;border:1px solid var(--border);border-radius:7px;margin-bottom:4px;font-size:11.5px">
                <span><b>${escapeHtml(gi.code || gi.id)}</b> · ${escapeHtml(gi.label)}</span>
                <select class="calPart-item-ans cal-item-ans" data-id="${escapeHtml(gi.id)}" data-label="${escapeHtml(gi.label)}" data-weight="${gi.weight || (gi.critical ? 0 : 15)}" data-critical="${gi.critical ? '1' : '0'}" data-ncg="${escapeHtml(gi.ncg_code || '')}" onchange="recalcCalDraftScore('calPart')" style="padding:3px 6px;border-radius:6px;border:1px solid var(--border);font-size:11.5px">
                  ${opts.map(o => `<option value="${o}">${o === 'NCG' ? 'NCG (Zera)' : o}</option>`).join('')}
                </select>
              </div>`;
            }).join('')}
          </div>` : ''}
        <label style="display:flex;align-items:center;gap:7px;font-size:12px;margin-bottom:8px;cursor:pointer">
          <input type="checkbox" id="calPartEvVerified" checked> Confirmo que verifiquei o contato (áudio/chat) e a evidência sistêmica no CRM.
        </label>
        <div class="field"><label>Justificativa / Observação da Avaliação</label><textarea id="calPartNotes" rows="2" placeholder="Justifique a nota, classificação sistêmica e desvios observados..."></textarea></div>
        <div style="display:flex;gap:8px;justify-content:flex-end">
          <button class="btn btn-ghost" onclick="closeModal()">Cancelar</button>
          <button class="btn" onclick="submitParticipantCalScore('${escapeHtml(s.session_id)}')">Registrar Minha Avaliação</button>
        </div>
      </div>
    </div>`;
  document.getElementById('detailModal').classList.remove('hidden');
}

async function submitParticipantCalScore(sessionId) {
  const items = Array.from(document.querySelectorAll('.cal-item-ans')).map(sel => ({
    id: sel.dataset.id, label: sel.dataset.label, answer: sel.value,
  }));
  try {
    await apiRequest(`/api/calibrations/${sessionId}/score`, {
      method: 'POST',
      body: JSON.stringify({
        participant_name: document.getElementById('calPartName').value.trim(),
        participant_role: document.getElementById('calPartRole').value,
        score: Number(document.getElementById('calPartScore').value || 0),
        has_ncg: document.getElementById('calPartNcg').value === '1',
        tabulation_ok: document.getElementById('calPartTabOk').value,
        root_cause_pillar: document.getElementById('calPartPillar').value,
        evidence_verified: Boolean(document.getElementById('calPartEvVerified')?.checked),
        items,
        notes: document.getElementById('calPartNotes').value.trim(),
      }),
    });
    closeModal();
    playNotificationBeep('eval_submitted');
    showToast('Avaliação registrada! Match de Nota, Classificação CRM, Pilar e Heatmap recalculados.');
    await renderCalibrationView(false);
    openCalibrationRoom(sessionId);
  } catch (err) { showToast(err.message); }
}

async function runAiCalibrationBenchmark(sessionId) {
  setGlobalBusyOverlay(true, 'IA Cajuí avaliando contato da calibração...', 'Comparando critério a critério contra o Gabarito QA');
  try {
    const res = await apiRequest(`/api/calibrations/${sessionId}/ai-score`, { method: 'POST', body: JSON.stringify({}) });
    setGlobalBusyOverlay(false);
    playNotificationBeep('upload_done');
    showToast(`Benchmark IA Cajuí concluído: nota ${res.ai_score} pts!`);
    await renderCalibrationView(false);
  } catch (err) {
    setGlobalBusyOverlay(false);
    showToast(err.message);
  }
}

async function saveCalibrationRoomUpdates(sessionId) {
  try {
    await apiRequest(`/api/calibrations/${sessionId}/update`, {
      method: 'POST',
      body: JSON.stringify({
        status: document.getElementById('calEditStatus').value,
        blind_mode: document.getElementById('calEditBlind').value === '1',
        golden_score: Number(document.getElementById('calEditGolden').value || 0),
        golden_tabulation_ok: document.getElementById('calEditTabOk')?.value || '',
        golden_pillar: document.getElementById('calEditPillar')?.value || '',
        system_evidence_note: document.getElementById('calEditSysNote')?.value.trim() || '',
        contact_description: document.getElementById('calEditDesc')?.value.trim() || '',
        meeting_minutes: document.getElementById('calEditMinutes').value.trim(),
        action_plan: document.getElementById('calEditAction').value.trim(),
      }),
    });
    showToast('Gabarito, classificação CRM, evidência e ata salvos!');
    await renderCalibrationView(false);
    openCalibrationRoom(sessionId);
  } catch (err) { showToast(err.message); }
}

async function promoteCalibrationToAiRule(sessionId) {
  const minutes = document.getElementById('calEditMinutes')?.value.trim();
  const s = (state.calibrationData?.sessions || []).find(x => x.session_id === sessionId);
  const ruleText = minutes || `Consenso da calibração ${sessionId} (${s?.title || ''}): seguir estritamente o gabarito validado em reunião.`;
  try {
    await apiRequest('/api/ai/calibrations', {
      method: 'POST',
      body: JSON.stringify({
        suggestion_type: 'Consenso de Calibração QA',
        scorecard_id: s?.scorecard_id || '',
        evaluation_id: s?.evaluation_id || '',
        suggested_rule: ruleText,
        auto_approve: true,
      }),
    });
    showToast('Consenso promovido e aprovado diretamente nas Regras da IA Cajuí!');
  } catch (err) { showToast(err.message); }
}

async function saveCalibrationSchedule() {
  try {
    await apiRequest('/api/calibrations/schedule', {
      method: 'POST',
      body: JSON.stringify({
        title: document.getElementById('schedTitle').value.trim(),
        calibration_model: document.getElementById('schedModel').value,
        weekday: document.getElementById('schedWeekday').value,
        time_slot: document.getElementById('schedTime').value.trim(),
        frequency: document.getElementById('schedFreq').value,
        participants_desc: document.getElementById('schedParts').value.trim(),
      }),
    });
    showToast('Encontro semanal adicionado à Agenda de Calibração!');
    await renderCalibrationView(false);
  } catch (err) { showToast(err.message); }
}

async function deleteCalibrationSchedule(schedId) {
  try {
    await apiRequest(`/api/calibrations/schedule/${schedId}`, { method: 'DELETE' });
    showToast('Horário removido da agenda semanal.');
    await renderCalibrationView(false);
  } catch (err) { showToast(err.message); }
}

/* ==================== STAFF PRODUCTIVITY (STRICTLY SEPARATED, ROLE-SCOPED) ==================== */
async function renderProductivityView() {
  const data = await apiRequest('/api/productivity');
  const me = data.self_summary || {};
  const tot = data.team_totals || {};
  const staff = data.staff || [];
  const cfg = data.settings || state.settings;

  document.getElementById('view-productivity').innerHTML = `
    <div class="card" style="background:linear-gradient(120deg,#162221 0%,#233B39 100%);color:#fff;border:0">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px">
        <div>
          <span style="font-size:11px;text-transform:uppercase;letter-spacing:.12em;color:var(--brand-primary);font-weight:700">Escopo de Visibilidade por Cargo</span>
          <h2 style="font-family:'Archivo Black',sans-serif;font-size:19px;margin:4px 0;color:#fff">${escapeHtml(data.scope_label || 'Produtividade')}</h2>
          <p style="font-size:12.5px;color:#C8DDD9">Metas configuradas: <b>${cfg.voice_daily_goal} monitorias Voz/dia</b> · <b>${cfg.chat_daily_goal} monitorias Digital/dia</b> · Tempo logado atualizado automaticamente a cada 30s.</p>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap">
          ${hasPermission('manage_users') ? `<button class="btn" style="background:var(--brand-primary);color:#12201F" onclick="navigateTo('settings')">Ajustar Metas de Produtividade</button>` : ''}
          <button class="btn btn-ghost" style="color:#fff;border-color:rgba(255,255,255,.3)" onclick="renderProductivityView()">Atualizar Agora</button>
        </div>
      </div>
    </div>

    <div class="stats-grid">
      <div class="stat-card"><div><small>Meu Tempo Logado (Total)</small><b>${formatHMS(me.logged_in_sec || 0)}</b><span>Hoje: ${formatHMS(me.logged_today_sec || 0)} na ferramenta</span></div><div class="stat-icon"><svg class="icon" viewBox="0 0 24 24"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg></div></div>
      <div class="stat-card"><div><small>Meu Tempo Auditando</small><b>${formatHMS(me.audit_duration_sec || 0)}</b><span>Ocupação: <b>${me.occupancy_pct || 0}%</b> · Média/mon.: ${formatDuration(me.avg_sec || 0)}</span></div><div class="stat-icon" style="background:var(--success-bg);color:var(--success)"><svg class="icon" viewBox="0 0 24 24"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg></div></div>
      <div class="stat-card"><div><small>Minhas Monitorias Hoje / Meta</small><b>${me.today_count || 0} / ${me.daily_goal || 10}</b><span>Total acumulado: ${me.total_count || 0} (Voz: ${me.voice_count || 0} · Digital: ${me.chat_count || 0})</span></div><div class="stat-icon" style="background:var(--brand-accent-tint);color:#865C30"><svg class="icon" viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/></svg></div></div>
      <div class="stat-card"><div><small>Volume do Escopo (${tot.staff_count || 1} pessoas)</small><b>${tot.total_evaluations || 0}</b><span>Tempo médio global: ${formatDuration(tot.avg_sec_per_audit || 0)}</span></div><div class="stat-icon" style="background:var(--ai-bg);color:var(--ai-accent)"><svg class="icon" viewBox="0 0 24 24"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/></svg></div></div>
    </div>

    <div class="card">
      <div class="card-header">
        <div>
          <h2>Painel Individual &amp; Equipe de Qualidade / Liderança (${staff.length})</h2>
          <span style="font-size:12px;color:var(--text-muted)">Monitor vê apenas a si mesmo · Analista vê a si mesmo + Monitores e Supervisores · Coordenação vê toda a equipe.</span>
        </div>
      </div>
      <div style="overflow-x:auto"><table>
        <thead><tr><th>Colaborador</th><th>Cargo</th><th>Tempo Logado (Hoje / Total)</th><th>Tempo Auditando</th><th>Ocupação</th><th>Voz / Digital</th><th>Hoje × Meta</th><th>Média / Mon.</th><th>Nota Média</th></tr></thead>
        <tbody>
          ${staff.map(s => {
            const pct = Math.min(100, Number(s.goal_attainment_pct || 0));
            return `<tr style="${s.is_self ? 'background:var(--brand-tint)' : ''}">
              <td>
                <div style="display:flex;align-items:center;gap:8px">
                  <span class="avatar-circle" style="width:28px;height:28px;font-size:10.5px">${s.avatar_url ? `<img src="${escapeHtml(s.avatar_url)}">` : escapeHtml(getInitials(s.full_name))}</span>
                  <div><b>${escapeHtml(s.full_name)}</b> ${s.is_self ? '<span class="badge badge-voice">Você</span>' : ''}<br><small style="color:var(--text-muted)">${escapeHtml(s.channel_focus)}</small></div>
                </div>
              </td>
              <td><span class="badge">${ROLE_LABELS[s.role] || s.role}</span></td>
              <td><b>${formatHMS(s.logged_today_sec)}</b><br><small style="color:var(--text-muted)">Total: ${formatHMS(s.logged_in_sec)}</small></td>
              <td><b>${formatHMS(s.audit_duration_sec)}</b></td>
              <td><span class="badge ${s.occupancy_pct >= 60 ? 'badge-success' : 'badge-warning'}">${s.occupancy_pct}%</span></td>
              <td>Voz: <b>${s.voice_count}</b> · Dig: <b>${s.chat_count}</b></td>
              <td>
                <div style="font-size:11.5px;font-weight:700">${s.today_count} / ${s.daily_goal} (${s.goal_attainment_pct}%)</div>
                <div class="progress-bar-bg"><div class="progress-bar-fill" style="width:${pct}%"></div></div>
              </td>
              <td><b>${formatDuration(s.avg_sec)}</b></td>
              <td>${s.avg_score !== null ? `<span class="badge ${s.avg_score >= 90 ? 'badge-success' : 'badge-warning'}">${s.avg_score}</span>` : '—'}</td>
            </tr>`;
          }).join('')}
        </tbody>
      </table></div>
    </div>`;
}

/* ==================== MY PROFILE VIEW (PHOTO, DISPLAY NAME, PASSWORD, ZEROING PREFERENCE) ==================== */
function renderProfileView() {
  const u = state.user || {};
  const disp = u.display_name || u.full_name || '';
  const autoZero = u.preferences?.auto_zero_on_ncg !== false;
  document.getElementById('view-profile').innerHTML = `
    <div class="grid-2">
      <div class="card">
        <div class="card-header"><h2>Meu Perfil &amp; Foto</h2><span class="badge badge-voice">${ROLE_LABELS[u.role] || u.role}</span></div>
        <div class="avatar-upload-box">
          <div class="avatar-xl" id="profileAvatarPreview">
            ${u.avatar_url ? `<img src="${escapeHtml(u.avatar_url)}" alt="${escapeHtml(disp)}">` : escapeHtml(getInitials(disp))}
          </div>
          <div style="flex:1;min-width:200px">
            <strong style="display:block;font-size:14px;color:var(--sidebar-bg)">${escapeHtml(disp)}</strong>
            <span style="display:block;font-size:12px;color:var(--text-muted)">${escapeHtml(u.corporate_email || '')} · Matrícula <b>${escapeHtml(u.employee_id || '')}</b></span>
            <div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap">
              <input type="file" id="avatarFileInput" class="hidden" accept="image/png,image/jpeg,image/webp" onchange="uploadProfileAvatar(this.files[0])">
              <button type="button" class="btn btn-sm" onclick="document.getElementById('avatarFileInput').click()">Alterar Foto de Perfil</button>
            </div>
          </div>
        </div>

        <div class="field">
          <label>Nome a ser exibido no portal</label>
          <input id="profDisplayName" value="${escapeHtml(disp)}" placeholder="Ex.: Jesica Sousa">
        </div>
        <div class="field">
          <label>Nome Completo (Cadastro Corporativo)</label>
          <input value="${escapeHtml(u.full_name || '')}" readonly style="background:#F7FAF9">
        </div>
        <div class="field">
          <label>Alterar Minha Senha de Acesso (deixe em branco para manter a atual)</label>
          <input id="profNewPassword" type="password" placeholder="Digite a nova senha (mín. 4 caracteres)">
        </div>
      </div>

      <div class="card">
        <div class="card-header"><h2>Preferências de Auditoria &amp; Zeramento</h2></div>
        <div class="switch-card">
          <div>
            <strong style="font-size:13px;color:var(--sidebar-bg);display:block">Zerar automaticamente ao marcar item NCG</strong>
            <span style="font-size:12px;color:var(--text-muted)">Se <b>marcado</b>, qualquer item crítico (NCG) zera automaticamente a ficha para 0 pts. Se <b>desmarcado</b>, aparece um botão na ficha para você <b>escolher na hora se quer zerar ou manter a nota parcial</b>.</span>
          </div>
          <input type="checkbox" id="profAutoZeroChk" ${autoZero ? 'checked' : ''}>
        </div>

        <div class="switch-card">
          <div>
            <strong style="font-size:13px;color:var(--sidebar-bg);display:block">Barra superior translúcida auto-ocultável (Hover)</strong>
            <span style="font-size:12px;color:var(--text-muted)">A barra superior desaparece suavemente ao navegar e reaparece ao passar o mouse no topo da tela.</span>
          </div>
          <input type="checkbox" id="profTopbarHideChk" ${state.topbarAutoHide ? 'checked' : ''}>
        </div>

        <div style="margin-top:16px;display:flex;gap:10px;flex-wrap:wrap">
          <button type="button" class="btn" onclick="saveProfileChanges()">Salvar Alterações do Perfil</button>
          <button type="button" class="btn btn-secondary" onclick="navigateTo('settings')">Ir para Metas &amp; Página</button>
        </div>
      </div>
    </div>`;
}

async function uploadProfileAvatar(file) {
  if (!file) return;
  showToast('Enviando foto de perfil...');
  const reader = new FileReader();
  reader.onload = async () => {
    try {
      const res = await apiRequest('/api/profile/avatar', {
        method: 'POST',
        body: JSON.stringify({ filename: file.name, content_base64: reader.result }),
      });
      state.user = res.user;
      updateNavProfileBadge();
      renderProfileView();
      showToast('Foto de perfil atualizada com sucesso!');
    } catch (err) { showToast(err.message); }
  };
  reader.readAsDataURL(file);
}

async function saveProfileChanges() {
  const display_name = (document.getElementById('profDisplayName')?.value || '').trim();
  const new_password = (document.getElementById('profNewPassword')?.value || '').trim();
  const auto_zero_on_ncg = Boolean(document.getElementById('profAutoZeroChk')?.checked);
  const topbar_autohide = Boolean(document.getElementById('profTopbarHideChk')?.checked);
  try {
    const res = await apiRequest('/api/profile', {
      method: 'PUT',
      body: JSON.stringify({
        display_name,
        new_password,
        preferences: { auto_zero_on_ncg, topbar_autohide },
      }),
    });
    state.user = res.user;
    state.topbarAutoHide = topbar_autohide;
    localStorage.setItem('cajui_qa_topbar_autohide', topbar_autohide ? '1' : '0');
    applyUiPreferences();
    updateNavProfileBadge();
    renderProfileView();
    showToast(auto_zero_on_ncg
      ? 'Perfil salvo! Zeramento automático NCG ativado.'
      : 'Perfil salvo! Você agora pode decidir na ficha se deseja zerar ou não ao marcar NCG.');
  } catch (err) { showToast(err.message); }
}

/* ==================== PAGE & GOALS SETTINGS VIEW ==================== */
async function renderSettingsView() {
  const res = await apiRequest('/api/settings');
  const s = res.settings || state.settings;
  state.settings = Object.assign(state.settings, s);
  const canEditGlobal = hasPermission('manage_users');

  document.getElementById('view-settings').innerHTML = `
    <div class="card">
      <div class="card-header">
        <div>
          <h2>Configurações de Página &amp; Metas de Monitoria</h2>
          <span style="font-size:12px;color:var(--text-muted)">Personalize a barra superior translúcida, a quantidade de monitorias por página e as metas diárias da equipe de Qualidade.</span>
        </div>
      </div>

      <div class="grid-2">
        <div class="field">
          <label>Estilo da Barra Superior Translúcida (Vidro / TranslucentTB)</label>
          <select id="cfgTopbarMode">
            <option value="glass_clear" ${(state.topbarMode || 'glass_clear') === 'glass_clear' ? 'selected' : ''}>Vidro Translúcido Clear (Estilo TranslucentTB — blur real sobre a página)</option>
            <option value="translucent_autohide" ${state.topbarMode === 'translucent_autohide' ? 'selected' : ''}>Vidro Auto-ocultar (revela ao passar o mouse no topo)</option>
            <option value="translucent_fixed" ${state.topbarMode === 'translucent_fixed' ? 'selected' : ''}>Translúcida Firme fixa no topo</option>
          </select>
        </div>
        <div class="field">
          <label>Quantidade de Monitorias por Página (Tabelas)</label>
          <select id="cfgPageSize">
            ${[10, 20, 50, 100].map(n => `<option value="${n}" ${Number(s.page_size) === n ? 'selected' : ''}>${n} monitorias por página</option>`).join('')}
          </select>
        </div>
        <div class="field">
          <label>Meta Diária de Monitorias · Canal Voz (por monitor)</label>
          <input id="cfgVoiceGoal" type="number" min="1" max="100" value="${Number(s.voice_daily_goal || 20)}" ${canEditGlobal ? '' : 'readonly'}>
        </div>
        <div class="field">
          <label>Meta Diária de Monitorias · Canal Chat / WhatsApp (por monitor)</label>
          <input id="cfgChatGoal" type="number" min="1" max="150" value="${Number(s.chat_daily_goal || 30)}" ${canEditGlobal ? '' : 'readonly'}>
        </div>
        <div class="field">
          <label>Dias Úteis / Mês (Base de Capacidade 5x2)</label>
          <input id="cfgWorkdays" type="number" min="1" max="31" value="${Number(s.monthly_workdays || 22)}" ${canEditGlobal ? '' : 'readonly'}>
        </div>
      </div>

      <div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap">
        <button class="btn" onclick="savePageSettings()">Salvar Configurações</button>
        <button class="btn btn-secondary" onclick="navigateTo('profile')">Ir para Meu Perfil</button>
      </div>
    </div>`;
}

async function savePageSettings() {
  const topbar_mode = document.getElementById('cfgTopbarMode').value;
  const page_size = Number(document.getElementById('cfgPageSize').value || 20);
  const voice_daily_goal = Number(document.getElementById('cfgVoiceGoal').value || 20);
  const chat_daily_goal = Number(document.getElementById('cfgChatGoal').value || 30);
  const monthly_workdays = Number(document.getElementById('cfgWorkdays').value || 22);

  state.topbarMode = topbar_mode;
  state.topbarAutoHide = topbar_mode === 'translucent_autohide';
  localStorage.setItem('cajui_qa_topbar_mode', topbar_mode);
  state.settings.page_size = page_size;
  applyUiPreferences();

  if (hasPermission('manage_users')) {
    try {
      const res = await apiRequest('/api/settings', {
        method: 'PUT',
        body: JSON.stringify({ topbar_mode, page_size, voice_daily_goal, chat_daily_goal, monthly_workdays }),
      });
      state.settings = Object.assign(state.settings, res.settings);
      showToast('Configurações de página e metas globais salvas com sucesso!');
    } catch (err) { showToast(err.message); }
  } else {
    showToast('Preferências locais de exibição salvas!');
  }
}

/* ==================== USERS & AUDIT LOGS ==================== */
async function renderUsersView() {
  const res = await apiRequest('/api/users');
  const users = res.users || [];
  document.getElementById('view-users').innerHTML = `
    <div class="card">
      <div class="card-header"><h2>Cadastrar Novo Colaborador</h2></div>
      <div class="grid-3">
        <div class="field"><label>Matrícula / ID</label><input id="newUserEmpId" placeholder="Ex.: MON04 ou AG099"></div>
        <div class="field"><label>Nome Completo</label><input id="newUserName" placeholder="Nome completo"></div>
        <div class="field"><label>E-mail Institucional</label><input id="newUserEmail" placeholder="nome.sobrenome@cajuifibra.com.br (opcional)"></div>
        <div class="field"><label>Cargo / Permissão</label><select id="newUserRole">
          <option value="monitor">Monitor de Qualidade</option>
          <option value="supervisor">Supervisor de Operações</option>
          <option value="agent">Agente / Operador</option>
          <option value="qa_analyst">Qualidade · Analista</option>
          ${hasPermission('manage_coordinators') ? '<option value="coordinator">Coordenação de Qualidade</option>' : ''}
        </select></div>
        <div class="field"><label>Canal / Habilidade</label><select id="newUserChannel"><option>Todos</option><option>Voz</option><option>Chat/Digital</option><option>Suporte</option><option>Financeiro</option><option>Comercial</option></select></div>
        <div class="field"><label>Senha Inicial</label><input id="newUserPassword" value="cajui2026"></div>
      </div>
      <button class="btn" onclick="createUser()">Criar Usuário</button>
    </div>

    <div class="card">
      <div class="card-header"><h2>Colaboradores Cadastrados (${users.filter(u => u.is_active).length} ativos)</h2></div>
      <div style="max-height:440px;overflow-y:auto"><table>
        <thead><tr><th>Matrícula</th><th>Nome</th><th>E-mail Institucional</th><th>Cargo</th><th>Canal / Sup.</th><th>Status</th><th></th></tr></thead>
        <tbody>
          ${users.map(u => `<tr>
            <td><code>${escapeHtml(u.employee_id)}</code></td><td><b>${escapeHtml(u.full_name)}</b></td><td><code>${escapeHtml(u.corporate_email)}</code></td>
            <td><span class="badge">${ROLE_LABELS[u.role] || u.role}</span></td>
            <td>${escapeHtml(u.channel_focus)} ${u.supervisor_name ? `· ${escapeHtml(u.supervisor_name)}` : ''}</td>
            <td><span class="badge ${u.is_active ? 'badge-success' : 'badge-danger'}">${u.is_active ? 'Ativo' : 'Desativado'}</span></td>
            <td style="text-align:right">${u.is_active && u.corporate_email !== state.user.corporate_email ? `<button class="btn btn-danger btn-sm" onclick="deactivateUser('${escapeHtml(u.employee_id)}')">Excluir</button>` : ''}</td>
          </tr>`).join('')}
        </tbody>
      </table></div>
    </div>`;
}

async function createUser() {
  try {
    await apiRequest('/api/users', {
      method: 'POST',
      body: JSON.stringify({
        employee_id: document.getElementById('newUserEmpId').value,
        full_name: document.getElementById('newUserName').value,
        corporate_email: document.getElementById('newUserEmail').value,
        role: document.getElementById('newUserRole').value,
        channel_focus: document.getElementById('newUserChannel').value,
        password: document.getElementById('newUserPassword').value,
      }),
    });
    showToast('Colaborador cadastrado com e-mail institucional!');
    renderUsersView();
  } catch (err) { showToast(err.message); }
}

async function deactivateUser(empId) {
  if (!confirm('Desativar este colaborador no portal?')) return;
  try {
    await apiRequest(`/api/users/${empId}`, { method: 'DELETE' });
    showToast('Colaborador removido.');
    renderUsersView();
  } catch (err) { showToast(err.message); }
}

/* ==================== HYBRID AI SETTINGS (QUALITY / COORDINATOR) ==================== */
async function renderAiSettingsView() {
  const res = await apiRequest('/api/ai/config');
  const c = res.config || {};
  document.getElementById('view-ai-settings').innerHTML = `
    <div class="card">
      <div class="card-header">
        <h2><svg class="icon" viewBox="0 0 24 24"><path d="M12 3l1.9 5.8L20 10.7l-5.2 2.4L12 19l-2.8-5.9L4 10.7l6.1-1.9Z"/></svg>Arquitetura Híbrida de IA · Transcrição Real (STT) + Copiloto RAG</h2>
        <span class="badge badge-success">RAG Ativo: ${c.kb_articles_indexed || 0} artigos KB + Trilha v3 + Monitorias do dia</span>
      </div>
      <p style="font-size:12.5px;color:var(--text-muted);margin-bottom:16px">
        As chaves ficam salvas <b>apenas localmente</b> em <code>data/ai_config.json</code> (ignorado pelo <code>.gitignore</code> — nunca vão para o GitHub). Ao ativar um motor, qualquer áudio (<code>.wav</code>, <code>.mp3</code> ou gravado no microfone) passa por Speech-to-Text real e o Copiloto responde usando RAG real da Base de Conhecimento da Cajuí.
      </p>

      <div class="field">
        <label>Motor de IA Ativo</label>
        <select id="aiProvider" onchange="toggleProviderFields()">
          <option value="groq" ${c.provider === 'groq' ? 'selected' : ''}>Groq Cloud (Recomendado · Grátis, Whisper Turbo + Llama 3.3 em &lt; 1s)</option>
          <option value="gemini" ${c.provider === 'gemini' ? 'selected' : ''}>Google Gemini API (Áudio nativo + Copiloto RAG)</option>
          <option value="ollama" ${c.provider === 'ollama' ? 'selected' : ''}>Local / Offline (Ollama + faster-whisper)</option>
          <option value="none" ${c.provider === 'none' ? 'selected' : ''}>Desativado (somente monitoria manual)</option>
        </select>
      </div>

      <div id="cfg-groq" class="card" style="box-shadow:none;background:#FAFDFC;margin-bottom:14px">
        <h3 style="font-size:13px;color:var(--brand-dark);margin-bottom:10px">Groq Cloud · Ultra-rápido (console.groq.com/keys)</h3>
        <div class="grid-3">
          <div class="field"><label>Groq API Key ${c.groq_api_key_set ? '(salva)' : ''}</label><input id="aiGroqKey" type="password" value="${escapeHtml(c.groq_api_key || '')}" placeholder="gsk_..."></div>
          <div class="field"><label>Modelo LLM (Copiloto RAG)</label><select id="aiGroqLlm"><option value="llama-3.3-70b-versatile" ${c.groq_llm_model === 'llama-3.3-70b-versatile' ? 'selected' : ''}>llama-3.3-70b-versatile (Recomendado)</option><option value="llama-3.1-8b-instant" ${c.groq_llm_model === 'llama-3.1-8b-instant' ? 'selected' : ''}>llama-3.1-8b-instant (Instantâneo)</option></select></div>
          <div class="field"><label>Modelo Speech-to-Text (Áudio Real)</label><select id="aiGroqStt"><option value="whisper-large-v3-turbo" ${c.groq_stt_model === 'whisper-large-v3-turbo' ? 'selected' : ''}>whisper-large-v3-turbo (Rápido PT-BR)</option><option value="whisper-large-v3" ${c.groq_stt_model === 'whisper-large-v3' ? 'selected' : ''}>whisper-large-v3 (Máxima precisão)</option></select></div>
        </div>
      </div>

      <div id="cfg-gemini" class="card" style="box-shadow:none;background:#FAFDFC;margin-bottom:14px">
        <h3 style="font-size:13px;color:var(--brand-dark);margin-bottom:10px">Google Gemini API (aistudio.google.com/apikey)</h3>
        <div class="grid-2">
          <div class="field"><label>Gemini API Key ${c.gemini_api_key_set ? '(salva)' : ''}</label><input id="aiGeminiKey" type="password" value="${escapeHtml(c.gemini_api_key || '')}" placeholder="AIza..."></div>
          <div class="field"><label>Modelo Gemini</label><select id="aiGeminiModel"><option value="gemini-3.5-flash-lite" ${c.gemini_model === 'gemini-3.5-flash-lite' ? 'selected' : ''}>gemini-3.5-flash-lite (Recomendado · Rápido + Áudio)</option><option value="gemini-3.5-flash" ${c.gemini_model === 'gemini-3.5-flash' ? 'selected' : ''}>gemini-3.5-flash (Multimodal completo)</option><option value="gemini-2.5-flash-lite" ${c.gemini_model === 'gemini-2.5-flash-lite' ? 'selected' : ''}>gemini-2.5-flash-lite (Legado)</option></select></div>
        </div>
      </div>

      <div id="cfg-ollama" class="card" style="box-shadow:none;background:#FAFDFC;margin-bottom:14px">
        <h3 style="font-size:13px;color:var(--brand-dark);margin-bottom:10px">Local / Offline (Ollama + faster-whisper)</h3>
        <div class="grid-2">
          <div class="field"><label>URL do Servidor Ollama</label><input id="aiOllamaUrl" value="${escapeHtml(c.ollama_url || 'http://127.0.0.1:11434')}"></div>
          <div class="field"><label>Modelo Local (leve p/ 8 GB RAM)</label><input id="aiOllamaModel" value="${escapeHtml(c.ollama_model || 'qwen2.5:3b')}"></div>
        </div>
      </div>

      <div style="display:flex;gap:10px;align-items:center;flex-wrap:wrap">
        <button class="btn" onclick="saveAiSettings()">Salvar Configurações de IA</button>
        <button class="btn btn-secondary" onclick="testAiSettings()">Testar Conexão &amp; Latência</button>
        <span id="aiTestResult" style="font-size:12.5px;font-weight:600"></span>
      </div>
    </div>`;
  toggleProviderFields();
}

function toggleProviderFields() {
  const p = document.getElementById('aiProvider')?.value;
  ['groq', 'gemini', 'ollama'].forEach(k => {
    const el = document.getElementById(`cfg-${k}`);
    if (el) el.style.opacity = (p === k) ? '1' : '0.45';
  });
}

function collectAiSettingsPayload() {
  return {
    provider: document.getElementById('aiProvider').value,
    groq_api_key: document.getElementById('aiGroqKey').value.trim(),
    groq_llm_model: document.getElementById('aiGroqLlm').value,
    groq_stt_model: document.getElementById('aiGroqStt').value,
    gemini_api_key: document.getElementById('aiGeminiKey').value.trim(),
    gemini_model: document.getElementById('aiGeminiModel').value,
    ollama_url: document.getElementById('aiOllamaUrl').value.trim(),
    ollama_model: document.getElementById('aiOllamaModel').value.trim(),
  };
}

async function saveAiSettings() {
  try {
    const res = await apiRequest('/api/ai/config', { method: 'POST', body: JSON.stringify(collectAiSettingsPayload()) });
    state.aiStatus = await apiRequest('/api/ai/status');
    showToast(`Configuração salva! Motor ativo: ${(res.config.provider || 'none').toUpperCase()}`);
    renderAiSettingsView();
  } catch (err) { showToast(err.message); }
}

async function testAiSettings() {
  const out = document.getElementById('aiTestResult');
  out.style.color = 'var(--text-muted)';
  out.textContent = 'Testando conexão em tempo real...';
  try {
    const res = await apiRequest('/api/ai/test', { method: 'POST', body: JSON.stringify(collectAiSettingsPayload()) });
    out.style.color = 'var(--success)';
    out.textContent = `Conectado (${res.provider.toUpperCase()} · ${res.latency_ms} ms): ${res.message}`;
  } catch (err) {
    out.style.color = 'var(--danger)';
    out.textContent = err.message;
  }
}

async function renderAuditLogsView() {
  const res = await apiRequest('/api/audit-logs');
  document.getElementById('view-audit-logs').innerHTML = `
    <div class="card">
      <div class="card-header"><h2>Trilha de Auditoria do Sistema (Exclusivo Coordenação)</h2></div>
      <table><thead><tr><th>Data / Hora</th><th>E-mail</th><th>Cargo</th><th>Ação</th><th>Alvo</th><th>Detalhes</th></tr></thead>
      <tbody>${(res.logs || []).map(l => `<tr><td>${escapeHtml(l.timestamp)}</td><td><code>${escapeHtml(l.actor_email)}</code></td><td><span class="badge">${ROLE_LABELS[l.actor_role] || l.actor_role}</span></td><td><b>${escapeHtml(l.action)}</b></td><td>${escapeHtml(l.target_id)}</td><td>${escapeHtml(l.details)}</td></tr>`).join('')}</tbody></table>
    </div>`;
}

/* ==================== TUTORIAL VIEW ==================== */
function renderTutorialView() {
  document.getElementById('view-tutorial').innerHTML = `
    <div class="card">
      <div class="card-header"><h2>Guia Rápido por Perfil · Cajuí QA</h2></div>
      <div class="grid-2">
        <div class="card" style="box-shadow:none;background:#FAFDFC">
          <h3 style="color:var(--brand-dark);margin-bottom:8px">1. Monitor de Qualidade</h3>
          <p style="font-size:12.5px;color:var(--text-muted)">1) Acesse via <b>Admin</b> com seu e-mail institucional.<br>2) Em <b>Nova Monitoria</b>, escolha a ficha, busque o operador (preenchimento automático) e anexe a gravação (<code>.wav</code>) ou chat (<code>.txt/.json</code>).<br>3) Avalie com o cronômetro ativo e use o <b>Assistente IA</b> ou o ícone ✨ nos campos quando quiser apoio.<br>4) Finalize, edite se precisar e baixe em <b>PDF</b>.</p>
        </div>
        <div class="card" style="box-shadow:none;background:#FAFDFC">
          <h3 style="color:var(--brand-dark);margin-bottom:8px">2. Agente / Operador</h3>
          <p style="font-size:12.5px;color:var(--text-muted)">1) Acesse via <b>Agente</b> com seu e-mail institucional ou matrícula.<br>2) Em <b>Minhas Monitorias</b>, abra a ficha completa no site ou baixe em <b>PDF</b>.<br>3) Se discordar de algum critério, marque a contestação no item exato.<br>4) Para aprovar, digite a <b>Senha Única</b> exibida no final da ficha.</p>
        </div>
        <div class="card" style="box-shadow:none;background:#FAFDFC">
          <h3 style="color:var(--brand-dark);margin-bottom:8px">3. Supervisor de Operações</h3>
          <p style="font-size:12.5px;color:var(--text-muted)">1) Acesse via <b>Admin</b> — o sistema reconhece automaticamente seu perfil de Supervisor.<br>2) Realize monitorias da sua equipe (contabilizadas separadamente na Produtividade) e feche o feedback das monitorias aplicadas.</p>
        </div>
        <div class="card" style="box-shadow:none;background:#FAFDFC">
          <h3 style="color:var(--brand-dark);margin-bottom:8px">4. Analista de Qualidade &amp; Coordenação</h3>
          <p style="font-size:12.5px;color:var(--text-muted)">• <b>Analista:</b> cadastra/exclui colaboradores, edita e <b>exclui monitorias</b>, julga contestações, vê produtividade global e <b>exporta CSV</b>.<br>• <b>Coordenação:</b> tudo que o Analista faz + gestão de Coordenadores e acesso exclusivo ao <b>Log de Auditoria</b>.</p>
        </div>
      </div>
    </div>`;
}

const dropzone = document.getElementById('mediaDropzone');
dropzone.addEventListener('dragover', e => { e.preventDefault(); dropzone.classList.add('dragover'); });
dropzone.addEventListener('dragleave', () => dropzone.classList.remove('dragover'));
dropzone.addEventListener('drop', e => { e.preventDefault(); dropzone.classList.remove('dragover'); if (e.dataTransfer.files[0]) handleMediaUpload(e.dataTransfer.files[0]); });

applyUiPreferences();
refreshCaptcha();
(async function initSession() {
  if (state.token) {
    try {
      const res = await apiRequest('/api/auth/me');
      state.user = res.user;
      await bootstrapAuthenticatedApp();
    } catch (e) {
      state.token = '';
      sessionStorage.removeItem('cajui_qa_token');
    }
  }
})();
</script>
</body>
</html>
"""


def main() -> None:
    logo = (ROOT_DIR / "img" / "logo_cajui_escuro.svg").read_text(encoding="utf-8")
    compact_logo = logo.replace('width="330" height="84"', 'width="155" height="40"')
    analytics_js = (Path(__file__).resolve().parent / "analytics_frontend_v12.js").read_text(encoding="utf-8")
    ai_qa_js = (Path(__file__).resolve().parent / "ai_qa_frontend.js").read_text(encoding="utf-8")
    html = (
        HTML_TEMPLATE.replace("<!--__BRAND_LOGO__-->", compact_logo)
        .replace("/*__ANALYTICS_V12_JS__*/", analytics_js + "\n" + ai_qa_js)
    )
    OUTPUT_HTML.write_text(html, encoding="utf-8")
    print(f"Cajuí QA frontend built successfully: {OUTPUT_HTML}")


if __name__ == "__main__":
    main()

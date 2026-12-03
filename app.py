import base64
import csv
import io
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

# ═════════════════════════════════════════════
# 기본 설정
# ═════════════════════════════════════════════
st.set_page_config(page_title="탄소중립도시", page_icon="🌱", layout="wide")

BASE_DIR = Path(__file__).parent          # 깃허브 저장소 최상위 폴더
PAGE_HEIGHT = 2600                        # 화면 높이(px). 아래가 잘리면 숫자를 키우세요.

# ─────────────────────────────────────────────
# 테마 (색상) 고르기: 아래 THEME 에 "sky", "green", "navy" 중 하나를 넣으세요
# ─────────────────────────────────────────────
THEME = "sky"

THEMES = {
    # 주색, 사이드바색, 중간색, 중간색2, 밝은색, 선택강조색, 연한배경1, 연한배경2, 페이지배경, (예비), 타임라인 날짜, 보조강조(초록)
    "sky":   ["#0369A1", "#0F1B2D", "#0284C7", "#0EA5E9", "#38BDF8", "#F59E0B", "#F0F9FF", "#E0F2FE", "#F2F4F7", "#BAE6FD", "#FDE68A", "#12B76A"],
    "green": ["#15803D", "#0F1F17", "#16A34A", "#22C55E", "#4ADE80", "#F59E0B", "#F0FDF4", "#DCFCE7", "#F3F5F2", "#BBF7D0", "#FDE68A", "#0EA5E9"],
    "navy":  ["#3B4F7A", "#111827", "#4B6396", "#6B84B8", "#93AEDB", "#E0A030", "#F1F4F9", "#E1E7F1", "#F4F5F7", "#C8D6EC", "#F3D27A", "#10B981"],
}
_t = THEMES.get(THEME, THEMES["sky"])
THEME_CSS = ";".join(
    f"--{k}:{v}" for k, v in zip(["p", "pd", "pm", "pm2", "pl", "acc", "t1", "t2", "bg", "eb", "hl", "acc2"], _t)
)



def image_data(name):
    """저장소의 이미지를 페이지에 바로 넣을 수 있는 형태로 바꿉니다."""
    p = BASE_DIR / name
    if not p.exists():
        return ""
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()



# ═════════════════════════════════════════════
# 홈페이지 (HTML · CSS · JavaScript)
# ═════════════════════════════════════════════
PAGE = r"""
<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap">
<style>
:root{__THEME__}
*{box-sizing:border-box}
body{margin:0;font-family:'Noto Sans KR',sans-serif;color:#13263A;background:var(--bg)}
a{color:var(--p);text-decoration:none}a:hover{color:var(--pm)}
button{font-family:inherit}

/* 헤더 */
header{position:relative;z-index:30;background:#fff;border-bottom:1px solid #D5DEE8}
.top{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:16px;padding:14px 48px}
.brand{display:flex;align-items:center;gap:16px;cursor:pointer}
.mark{width:56px;height:56px;border-radius:50%;background:linear-gradient(135deg,var(--p),var(--pl));display:flex;align-items:center;justify-content:center}
.brand .name{font-size:24px;font-weight:900;color:var(--p);letter-spacing:-.5px}
.brand .sub{font-size:13px;color:#4A6076;margin-top:2px}
.search{display:flex;gap:8px;flex:0 1 400px;min-width:240px}
.search .box{position:relative;flex:1;display:flex}
.search input{flex:1;width:100%;height:44px;padding:0 52px 0 18px;border:1px solid #9FB4C9;border-radius:22px;font-size:15px;font-family:inherit;color:#13263A}
.search .go{position:absolute;right:6px;top:5px;width:34px;height:34px;border:0;border-radius:50%;background:none;cursor:pointer;display:flex;align-items:center;justify-content:center}
.pill{height:44px;padding:0 18px;border:1px solid #9FB4C9;border-radius:22px;background:#fff;color:var(--p);font-size:14px;cursor:pointer}
.bar{height:4px;background:linear-gradient(90deg,var(--p) 0%,var(--pm2) 60%,var(--pl) 100%)}

/* 메뉴 */
nav{position:relative;background:#fff;border-top:1px solid #E3EAF1}
.navgrid{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));max-width:1280px;margin:0 auto}
.nt{height:62px;padding:0 8px;background:none;border:0;border-bottom:3px solid transparent;font-size:17px;font-weight:700;color:#13263A;cursor:pointer}
.nt.on{border-bottom-color:var(--p);color:var(--p);font-weight:900}
.mega{display:none;position:absolute;left:0;right:0;top:100%;z-index:60;background:#fff;box-shadow:0 14px 26px rgba(19,38,58,.16);border-top:1px solid #E3EAF1;border-bottom:1px solid #D5DEE8}
nav.open .mega{display:block}
.col{border-left:1px solid #E3EAF1;padding:18px 10px 22px;display:flex;flex-direction:column;gap:2px;min-height:130px}
.mi{background:none;border:0;padding:9px 6px;font-size:15px;line-height:1.5;color:#13263A;cursor:pointer;word-break:keep-all}
.mi:hover{color:var(--p);font-weight:700}

/* 메인 배너 */
.hero{position:relative;overflow:hidden;background:linear-gradient(115deg,var(--pd) 0%,var(--p) 62%,var(--pm) 100%);color:#fff;padding:84px 48px}
.hero .c1{position:absolute;right:-120px;top:-160px;width:560px;height:560px;border-radius:50%;background:var(--pl);opacity:.14}
.hero .c2{position:absolute;right:160px;bottom:-220px;width:400px;height:400px;border-radius:50%;background:rgba(255,255,255,.05)}
.hero .in{position:relative;max-width:900px}
.eyebrow{display:flex;align-items:center;gap:12px;font-size:13px;font-weight:700;letter-spacing:2px;color:var(--eb)}
.eyebrow span{width:36px;height:3px;background:var(--acc);display:block}
.hero h1{margin:18px 0;font-size:50px;line-height:1.25;font-weight:900;letter-spacing:-1px}
.hero p{margin:0;font-size:18px;line-height:1.8;color:var(--t2)}

/* 본문 */
main{padding:36px 48px 64px;max-width:1440px;margin:0 auto}
.crumb{font-size:14px;color:#4A6076;margin-bottom:6px}
.ptitle{font-size:30px;font-weight:900;margin:0 0 20px}
.subs{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:22px}
.sb{padding:10px 20px;border-radius:6px;font-size:15px;font-weight:500;cursor:pointer;background:#fff;color:var(--p);border:1px solid #B5C8DC}
.sb.on{font-weight:700;background:var(--t2);border:2px solid var(--p)}
.panel{background:#fff;border-top:2px solid var(--p);margin-bottom:24px}
.row{display:flex;gap:32px;flex-wrap:wrap;padding:24px 28px;border-bottom:1px solid #DCE4EC}
.row .tag{flex:0 0 180px;font-size:15px;font-weight:700;color:var(--p);line-height:1.6}
.row .body{flex:1 1 420px;min-width:0}
.row h3{margin:0 0 8px;font-size:19px;font-weight:700;line-height:1.5}
.row p{margin:0;font-size:16px;line-height:1.85;color:#31475C;white-space:pre-line}
.lbl{font-size:15px;font-weight:700;color:var(--p);margin:12px 0 4px}
.gomenu{margin-top:12px;height:36px;padding:0 16px;border:1px solid var(--p);border-radius:18px;background:#fff;color:var(--p);font-size:14px;cursor:pointer}

/* 홈 바로가기 카드 */
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px;margin-bottom:28px}
.card{display:flex;flex-direction:column;justify-content:flex-start;background:#fff;border:1px solid #DCE4EC;border-top:3px solid var(--p);border-radius:6px;padding:24px;cursor:pointer;text-align:left}
.card:hover{box-shadow:0 8px 20px rgba(19,38,58,.10)}
.card .k{font-size:13px;font-weight:700;color:var(--acc);letter-spacing:1px}
.card h3{margin:8px 0;font-size:20px;font-weight:900;color:#13263A}
.card p{margin:0;font-size:14px;line-height:1.7;color:#4A6076}
.sec{font-size:22px;font-weight:900;margin:8px 0 14px}

/* 추진경위 타임라인 */
.tl{background:#fff;border-top:2px solid var(--p);padding:36px 24px 16px}
.tlhead{display:flex;justify-content:center;margin-bottom:36px}
.tlhead div{background:var(--p);color:#fff;font-size:19px;font-weight:900;padding:10px 44px;border-radius:6px}
.tr{display:flex}
.tr.rev{flex-direction:row-reverse}
.tc{flex:1;min-width:0;padding:0 8px 36px;display:flex;flex-direction:column;align-items:flex-end}
.tr.rev .tc{align-items:flex-start}
.ban{min-height:40px;display:flex;align-items:center;max-width:100%;background:var(--p);color:#fff;font-size:17px;line-height:1.4;padding:6px 34px 6px 22px;clip-path:polygon(0 0,calc(100% - 16px) 0,100% 50%,calc(100% - 16px) 100%,0 100%)}
.tr.rev .ban{padding:6px 22px 6px 34px;clip-path:polygon(16px 0,100% 0,100% 100%,16px 100%,0 50%)}
.ban b{color:var(--hl);margin-right:10px}
.tbox{margin-top:10px;width:100%;max-width:560px;border:1px solid #B5C8DC;border-radius:8px;padding:14px 18px;font-size:15px;line-height:1.8;color:#31475C;white-space:pre-line;background:#fff}
.tm{flex:0 0 72px;position:relative;display:flex;justify-content:center}
.line{position:absolute;left:50%;margin-left:-2px;width:4px;background:var(--p);top:0;bottom:0}
.tr:first-child .line{top:20px}.tr:last-child .line{bottom:calc(100% - 20px)}
.dot{position:relative;z-index:1;width:40px;height:40px;border-radius:50%;background:var(--p);color:#fff;display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:900;box-shadow:0 0 0 4px #fff}

/* 선도도시 */
.cities{display:flex;gap:10px;flex-wrap:wrap;margin:0 0 18px}
.cb{height:44px;padding:0 20px;border-radius:22px;font-size:15px;font-weight:700;cursor:pointer;background:#fff;color:var(--p);border:1px solid var(--p)}
.cb.on{background:var(--acc);border-color:var(--acc);color:#fff}
.city{background:#fff;border-top:2px solid var(--p);padding:28px 32px;display:flex;gap:32px;flex-wrap:wrap}
.city .info{flex:1 1 420px;min-width:0}
.city .pic{flex:1 1 420px;min-width:0}
.city .pic img{width:100%;height:auto;border:1px solid #DCE4EC;border-radius:6px;display:block}
.city h3{margin:0 0 14px;font-size:26px;font-weight:900}
.vision{font-size:19px;font-weight:700;line-height:1.6;margin-bottom:18px}
table.it{width:100%;border-collapse:collapse;font-size:15px;margin-bottom:18px}
table.it th{width:110px;text-align:left;background:var(--t1);color:var(--p);padding:10px 14px;border-bottom:1px solid #DCE4EC;vertical-align:top}
table.it td{padding:10px 14px;border-bottom:1px solid #DCE4EC;line-height:1.7;color:#31475C}
.dl{display:inline-flex;align-items:center;gap:8px;height:44px;padding:0 20px;border-radius:22px;background:var(--p);color:#fff !important;font-size:15px;font-weight:700}
.dl:hover{background:var(--pm)}
.mapbox{flex:0 1 440px;min-width:280px}
.kmap{width:100%;height:auto;display:block}
.mapbox.wide{flex:1 1 480px}
.gmap{width:100%;height:600px;border:1px solid #EAECF0;border-radius:12px;overflow:hidden;background:#E8EEF4}
.kmap .land{fill:var(--t2);stroke:var(--pm);stroke-opacity:.55;stroke-width:1.5;stroke-linejoin:round}
.pin{cursor:pointer;outline:none}
.pin .dotc{fill:var(--p);fill-opacity:.8;stroke:#fff;stroke-width:3}
.pin .lab{fill:#fff;stroke:var(--p);stroke-width:1.2}
.pin text{font-size:14px;font-weight:700;fill:var(--p);font-family:'Noto Sans KR',sans-serif}
.pin:hover .lab,.pin:focus .lab{fill:var(--t1)}
.pin.on .dotc{fill:var(--acc);fill-opacity:1}
.pin.on .lab{fill:var(--acc);stroke:var(--acc)}
.pin.on text{fill:#fff}
.cimg{width:100%;height:auto;border:1px solid #DCE4EC;border-radius:6px;display:block;margin-top:4px}
.mins{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:20px}
.min{display:flex;flex-direction:column;gap:10px;background:#fff;border:1px solid #DCE4EC;border-top:3px solid var(--p);border-radius:6px;padding:28px;color:#13263A !important;transition:box-shadow .15s,transform .15s}
.min:hover{box-shadow:0 10px 24px rgba(19,38,58,.12);transform:translateY(-2px)}
.mtop{display:flex;align-items:center;justify-content:space-between}
.mname{font-size:22px;font-weight:900;color:#13263A}
.marr{width:36px;height:36px;border-radius:50%;background:var(--t1);color:var(--p);display:flex;align-items:center;justify-content:center;font-size:18px;font-weight:700}
.min:hover .marr{background:var(--p);color:#fff}
.min p{margin:0;font-size:15px;line-height:1.7;color:#4A6076}
.murl{font-size:14px;font-weight:700;color:var(--p)}
.empty{padding:28px;border:1px dashed #9FB4C9;border-radius:8px;font-size:16px;color:#4A6076;background:#fff}

/* 자료실 */
.frow{display:flex;align-items:center;gap:16px;padding:16px 28px;border-bottom:1px solid #DCE4EC}
.ft{flex:0 0 70px;text-align:center;font-size:12px;font-weight:700;padding:4px 0;border-radius:4px;background:var(--t1);color:var(--p)}
.fn{flex:1;font-size:16px;min-width:0;word-break:break-all}
.fd{height:36px;padding:0 16px;border:1px solid var(--p);border-radius:18px;color:var(--p);font-size:14px;display:inline-flex;align-items:center}

/* 계산기 */
.calc{background:#fff;border-top:2px solid var(--p);padding:28px 40px 32px;margin-bottom:24px}
.calc label{display:flex;flex-direction:column;gap:6px;font-size:14px;font-weight:700;color:#31475C}
.calc input{width:180px;height:44px;padding:0 14px;border:1px solid #9FB4C9;border-radius:6px;font-size:16px;font-family:inherit}
.cr{display:flex;gap:20px;align-items:center;flex-wrap:wrap;margin-top:14px}
.cr .n{flex:0 0 190px;font-size:16px;font-weight:700}
.cr .n small{display:block;font-size:12px;font-weight:400;color:#4A6076}
.cr .track{flex:1 1 280px;min-width:200px;height:22px;background:#E8EEF4;border-radius:4px;overflow:hidden}
.cr .fill{height:100%;border-radius:4px}
.cr .v{flex:0 0 250px;font-size:15px}
.msg{margin-top:22px;padding:16px 20px;background:var(--t1);border-left:4px solid var(--acc);font-size:16px;line-height:1.8}
.note{margin-top:14px;font-size:13px;line-height:1.7;color:#4A6076}

/* 왼쪽 세부메뉴 */
.layout{display:flex;gap:40px;align-items:flex-start}
.side{flex:0 0 240px;position:sticky;top:16px;background:#fff;border:1px solid #D5DEE8;border-radius:8px;overflow:hidden}
.side-head{background:linear-gradient(115deg,var(--pd) 0%,var(--p) 70%,var(--pm) 100%);color:#fff;font-size:21px;font-weight:900;padding:30px 24px;letter-spacing:-.5px}
.side ul{list-style:none;margin:0;padding:8px 0}
.side li button{width:100%;display:flex;align-items:center;justify-content:space-between;gap:8px;min-height:52px;padding:10px 24px;background:none;border:0;border-left:4px solid transparent;font-size:16px;font-weight:500;color:#13263A;text-align:left;cursor:pointer;word-break:keep-all}
.side li button:hover{background:var(--bg);color:var(--p)}
.side li button.on{background:var(--t1);border-left-color:var(--p);color:var(--p);font-weight:900}
.side .arr{color:#9FB4C9;font-size:18px}
.side li button.on .arr{color:var(--p)}
.content{flex:1;min-width:0}
.content .ptitle{padding-bottom:16px;border-bottom:1px solid #D5DEE8}

footer{margin:0 48px;padding:24px 0 40px;border-top:1px solid #D5DEE8;font-size:14px;color:#4A6076}

@media (max-width:760px){
  .top,main,.hero{padding-left:20px;padding-right:20px}
  .navgrid{grid-template-columns:repeat(3,1fr)}
  .hero h1{font-size:34px}
  .layout{flex-direction:column;gap:20px}.side{position:static;width:100%;flex:none}
  .tr,.tr.rev{flex-direction:row}.tc,.tr.rev .tc{align-items:flex-start}.tr>div:last-child{display:none}
}
/* ───── 대시보드 레이아웃 ───── */
body{background:var(--bg);color:#101828}
.app{display:flex;min-height:100vh}
.sb{width:270px;flex:none;background:var(--pd);color:#C7D0DD;padding:26px 18px;position:sticky;top:0;height:100vh;overflow-y:auto}
.sb-logo{display:flex;align-items:center;gap:12px;background:none;border:0;color:#fff;cursor:pointer;text-align:left;padding:0 6px;margin-bottom:30px}
.sb-logo i{width:40px;height:40px;border-radius:11px;background:linear-gradient(135deg,var(--acc2),var(--pl));flex:none}
.sb-logo span{font-size:20px;font-weight:900;line-height:1.2}
.sb-logo small{display:block;font-size:11px;font-weight:400;color:#8A97AB;margin-top:3px}
.sb-grp{font-size:12px;letter-spacing:1.5px;color:#6B7A90;margin:0 12px 10px}
.sb-it{width:100%;display:flex;justify-content:space-between;align-items:center;padding:12px 14px;border:0;border-radius:10px;background:none;color:#C7D0DD;font-size:15px;cursor:pointer;margin-bottom:2px;text-align:left}
.sb-it:hover{background:rgba(255,255,255,.06);color:#fff}
.sb-it.on{background:rgba(255,255,255,.10);color:#fff;font-weight:700}
.sb-it .car{font-size:11px;color:#6B7A90}
.sb-subs{margin:2px 0 8px;padding-left:12px;border-left:1px solid rgba(255,255,255,.12);margin-left:20px}
.sb-sub{display:block;width:100%;text-align:left;padding:9px 12px;border:0;background:none;color:#8A97AB;font-size:14px;cursor:pointer;border-radius:8px}
.sb-sub:hover{color:#fff}
.sb-sub.on{color:#fff;font-weight:700;background:rgba(255,255,255,.06)}
.sb-sub.on:before{content:"";display:inline-block;width:6px;height:6px;border-radius:50%;background:var(--acc2);margin-right:8px;vertical-align:middle}
.mainwrap{flex:1;min-width:0;padding:30px 40px 0}
.topbar{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap;margin-bottom:26px}
.topbar .crumb{font-size:13px;color:#667085;margin-bottom:4px;min-height:18px}
.topbar .ptitle{margin:0;font-size:28px;font-weight:900;border:0;padding:0}
.psub{margin-top:4px;color:#667085;font-size:15px}
.topbar .search{flex:0 1 380px;min-width:240px}
.topbar .search input{border-radius:12px;border:1px solid #D0D5DD;background:#fff;padding:0 44px 0 16px}
.topbar .search .go{position:absolute;right:14px;top:13px}
main{padding:0 0 40px;max-width:none}
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:20px;margin-bottom:22px}
.kpi{background:#fff;border:1px solid #EAECF0;border-radius:16px;padding:22px 24px}
.kpi span{font-size:14px;color:#667085}
.kpi b{display:block;font-size:34px;font-weight:900;margin:8px 0 4px;color:#101828}
.kpi small{font-size:13px;font-weight:700;color:var(--acc2)}
.dash{display:grid;grid-template-columns:1.4fr 1fr;gap:20px}
.dcard{background:#fff;border:1px solid #EAECF0;border-radius:16px;padding:24px}
.dhead{display:flex;justify-content:space-between;align-items:center;margin-bottom:14px}
.dhead h3{margin:0;font-size:18px}
.more{border:0;background:none;color:var(--p);font-size:14px;font-weight:700;cursor:pointer}
.homemap{background:linear-gradient(160deg,var(--t1),#ECFDF3);border-radius:12px;padding:10px}
.homemap .kmap{max-height:520px;margin:0 auto}
.hint{margin:10px 0 0;font-size:13px;color:#667085}
.lnk{display:flex;align-items:center;justify-content:space-between;padding:18px;border:1px solid #EAECF0;border-radius:12px;margin-bottom:12px;color:#101828 !important}
.lnk:hover{border-color:var(--pl);box-shadow:0 6px 16px rgba(16,24,40,.08)}
.lnk b{display:block;font-size:16px}.lnk small{display:block;font-size:13px;color:#667085;margin-top:2px}
.lnk i{font-style:normal;font-weight:700;color:var(--p);font-size:18px}
/* 본문 카드 모서리 둥글게 */
.panel,.tl,.city,.calc{border-radius:16px;border:1px solid #EAECF0;border-top:1px solid #EAECF0;overflow:hidden}
.row:last-child{border-bottom:0}
.row .tag{color:var(--p)}
footer{margin:0;padding:24px 0 30px;border-top:1px solid #EAECF0;color:#667085}
@media (max-width:900px){
  .app{flex-direction:column}.sb{position:static;width:100%;height:auto}
  .mainwrap{padding:24px 18px 0}.kpis{grid-template-columns:repeat(2,1fr)}.dash{grid-template-columns:1fr}
}
/* ───── 공정관리 ───── */
.ptools{display:flex;justify-content:space-between;align-items:center;gap:12px;margin:-6px 0 16px;flex-wrap:wrap}
.editbtn{display:inline-flex;align-items:center;gap:8px;height:42px;padding:0 20px;border-radius:12px;background:var(--pd);color:#fff !important;font-size:15px;font-weight:700}
.editbtn:before{content:"";width:14px;height:14px;background:currentColor;-webkit-mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 20h9'/%3E%3Cpath d='M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z'/%3E%3C/svg%3E") center/contain no-repeat;mask:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='black' stroke-width='2.5' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M12 20h9'/%3E%3Cpath d='M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z'/%3E%3C/svg%3E") center/contain no-repeat}
.editbtn:hover{background:var(--p)}
.ptable .tn small.tdesc{color:#475467;font-size:12px;line-height:1.5;margin:3px 0 4px;max-width:420px}
.notice{background:#FFFAEB;border:1px solid #FEDF89;color:#93370D;border-radius:12px;padding:12px 16px;font-size:14px;margin-bottom:16px}
.badge{display:inline-block;padding:3px 10px;border-radius:20px;font-size:13px;font-weight:700;white-space:nowrap}
.badge.ok{background:#ECFDF3;color:#067647}.badge.warn{background:#FFFAEB;color:#B54708}.badge.bad{background:#FEF3F2;color:#B42318}.badge.done{background:var(--t2);color:var(--p)}
.pstat{display:flex;align-items:center;gap:14px;flex-wrap:wrap;background:#fff;border:1px solid #EAECF0;border-left:6px solid #12B76A;border-radius:16px;padding:18px 22px;margin-bottom:20px;font-size:17px}
.pstat.warn{border-left-color:#F79009}.pstat.bad{border-left-color:#F04438}.pstat.done{border-left-color:var(--p)}
.pstat .badge{font-size:15px;padding:5px 14px}.pgap{margin-left:auto;color:#667085;font-size:15px;font-weight:700}
.kpi small.neg{color:#D92D20}
.scurve{width:100%;height:auto;display:block}
.scurve .gl{stroke:#EAECF0}.scurve .ax{font-size:12px;fill:#667085;font-family:'Noto Sans KR',sans-serif}
.scurve .today{stroke:#98A2B3;stroke-dasharray:4 4}
.scurve .lp{fill:none;stroke:var(--p);stroke-width:2.5;stroke-dasharray:7 5}
.scurve .la{fill:none;stroke:var(--acc2);stroke-width:3.5;stroke-linejoin:round}
.scurve .pa{fill:var(--acc2);stroke:#fff;stroke-width:2}
.legend{display:flex;gap:18px;font-size:13px;color:#475467;margin-top:6px;flex-wrap:wrap}
.legend i{display:inline-block;width:18px;height:4px;border-radius:2px;margin-right:6px;vertical-align:middle}
.legend .k1{background:repeating-linear-gradient(90deg,var(--p) 0 6px,transparent 6px 9px)}.legend .k2{background:var(--acc2)}
.legend .k3{background:var(--t2);height:10px}.legend .k4{background:#98A2B3;width:2px;height:12px}
.lrow{display:flex;align-items:center;gap:10px;padding:10px 0;border-bottom:1px solid #F2F4F7;font-size:14px}
.lrow .ln{flex:1;font-weight:700}.lrow .lv{color:#667085;font-size:13px}
table.ptable{width:100%;border-collapse:collapse;font-size:14px;min-width:980px}
.ptable th{background:#F9FAFB;color:#475467;font-weight:700;text-align:left;padding:12px 14px;border-bottom:1px solid #EAECF0;white-space:nowrap}
.ptable td{padding:14px;border-bottom:1px solid #F2F4F7;vertical-align:middle}
.ptable .num{text-align:right;white-space:nowrap}
.ptable .tn{min-width:220px}.ptable .tn b{display:block;font-size:15px}.ptable .tn small{display:block;color:#667085;font-size:12px;margin-top:2px}.ptable .tn small.tnote{color:#B54708}
.ptable .gt{width:42%;min-width:340px}
.gmon{position:relative;height:16px}.gmon span{position:absolute;font-size:11px;color:#667085;transform:translateX(-2px)}
.gtrack{position:relative;height:22px;background:#F9FAFB;border-radius:6px}
.gbar{position:absolute;top:3px;height:16px;background:var(--t2);border-radius:5px;overflow:hidden}
.gfill{height:100%;background:var(--acc2)}.gfill.warn{background:#F79009}.gfill.bad{background:#F04438}.gfill.done{background:var(--p)}
.gnow{position:absolute;top:-3px;bottom:-3px;width:2px;background:#98A2B3}
/* ───── 세부 공정표 (공정보고표 형식) ───── */
.gtitle{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin:0 0 12px;font-size:18px}
.gtitle span{color:#475467;font-size:15px}
.glegend{margin-left:auto;display:flex;align-items:center;gap:6px;font-size:13px}
.glegend i{display:inline-block;margin-left:10px}
.lg1{width:28px;height:12px;background:#D9D9D9}.lg2{width:28px;height:3px;background:#1D4ED8}.lg3{width:0;height:14px;border-left:2px dashed #E11D48}
.gwrap{padding:0;overflow-x:auto}
.gtable{border-collapse:collapse;table-layout:fixed;width:100%;min-width:1000px;font-size:13px}
.gtable th{overflow:hidden;background:#F2F4F7;color:#344054;font-weight:700;border:1px solid #D0D5DD;padding:6px 4px;text-align:center;white-space:nowrap}
.gtable th.gd{font-size:10px;font-weight:600;padding:4px 0;letter-spacing:-.5px}
.gtable td{border:1px solid #D0D5DD;padding:8px;vertical-align:middle;background:#fff}
.gtable .gp{text-align:center;font-weight:700;background:#F9FAFB;line-height:1.5}
.gtable .gn{font-weight:700;line-height:1.5}
.gtable .gc{color:#475467;font-size:12px;line-height:1.55}
.gnote{display:block;color:#B54708;margin-top:4px}
.gtable .gr{text-align:center;white-space:nowrap}
.gtable .gr b{display:block;font-size:15px}.gtable .gr small{display:block;color:#667085;font-size:11px;margin:1px 0 5px}
.gtable .gcell{padding:0;position:relative}
.garea{position:relative;height:100%;min-height:62px;background-image:linear-gradient(to right,#E4E7EC 1px,transparent 1px);background-size:calc(100% / var(--n)) 100%}
.gplan{position:absolute;top:50%;height:18px;transform:translateY(-50%);background:#D9D9D9}
.gact{position:absolute;top:50%;height:3px;transform:translateY(-50%);background:#1D4ED8;border-radius:2px}
.gtoday{position:absolute;top:0;bottom:0;border-left:2px dashed #E11D48;opacity:.8}
/* ───── 블로그 글 ───── */
.blog{max-width:760px;margin:0 auto;background:#fff;border:1px solid #EAECF0;border-radius:16px;padding:48px 56px 40px;color:#222;font-size:17px;line-height:1.9}
.bcat{display:inline-block;font-size:14px;font-weight:700;color:var(--acc2);margin-bottom:10px}
.btitle{font-size:32px;line-height:1.4;margin:0 0 20px;font-weight:900;letter-spacing:-.5px;color:#111}
.bauthor{display:flex;align-items:center;gap:12px;padding-bottom:22px;border-bottom:1px solid #EAECF0;margin-bottom:30px}
.bava{width:42px;height:42px;border-radius:50%;background:linear-gradient(135deg,var(--acc2),var(--pl));flex:none}
.bauthor b{display:block;font-size:15px}.bauthor small{display:block;font-size:13px;color:#888}
.bcover{border-radius:14px;min-height:220px;padding:28px 32px;color:#fff;display:flex;flex-direction:column;justify-content:flex-end;gap:8px;margin-bottom:28px}
.bcover span{font-size:13px;font-weight:700;opacity:.85;letter-spacing:1px}.bcover b{font-size:24px;line-height:1.4}
.blead{font-size:18px;color:#444;margin:0 0 28px}
.btoc{background:#F7F8FA;border-radius:12px;padding:20px 26px;margin-bottom:36px;font-size:15px}
.btoc b{font-size:15px}.btoc ol{margin:8px 0 0;padding-left:20px}.btoc a{color:#333}.btoc a:hover{color:var(--p);text-decoration:underline}
.bsec{margin:0 0 8px}
.bkick{font-size:13px;font-weight:700;color:var(--p);margin-bottom:4px}
.bsec h2{font-size:23px;line-height:1.45;margin:0 0 14px;padding-left:12px;border-left:4px solid var(--acc2);color:#111}
.bsec p{margin:0 0 14px}
.bsec ul{margin:0 0 14px;padding:16px 22px 16px 40px;background:#F9FAFB;border-radius:10px}
.bsec li{margin:4px 0}
.bans{display:flex;gap:12px;background:#F7F8FA;border-radius:12px;padding:18px 22px}
.bans>b{color:var(--acc2);font-size:20px;line-height:1.6}.bans p:last-child,.bans ul:last-child{margin-bottom:0}
.bdiv{display:flex;justify-content:center;gap:10px;margin:34px 0}
.bdiv span{width:6px;height:6px;border-radius:50%;background:#D0D5DD}
.bcalc{margin:0 0 36px}.bcalc .calc{padding:24px;border-radius:14px}
.bcalc .cr .n{flex:0 0 150px}.bcalc .cr .v{flex:0 0 220px}
.btags{display:flex;flex-wrap:wrap;gap:8px;margin:40px 0 24px}
.btags span{font-size:14px;color:var(--p);background:var(--t1);border-radius:20px;padding:5px 14px}
.bfoot{display:flex;align-items:center;justify-content:space-between;border-top:1px solid #EAECF0;border-bottom:1px solid #EAECF0;padding:16px 0;font-size:15px;color:#555}
.blike{height:40px;padding:0 20px;border-radius:20px;border:1px solid #D0D5DD;background:#fff;font-size:15px;cursor:pointer}
.blike:before{content:"♡ "}.blike.on{border-color:#F04438;color:#F04438}.blike.on:before{content:"♥ "}
.bmore{margin-top:28px}.bmore>b{display:block;font-size:16px;margin-bottom:12px}
.bother{display:flex;align-items:center;gap:14px;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid #F2F4F7;padding:12px 0;cursor:pointer}
.bother:hover b{color:var(--p);text-decoration:underline}
.bthumb{width:72px;height:52px;border-radius:8px;flex:none}
.bother small{display:block;font-size:12px;color:#888}.bother b{display:block;font-size:15px;color:#222;line-height:1.5}
@media (max-width:900px){.blog{padding:28px 20px}.btitle{font-size:26px}}
</style>
</head>
<body>
<div class="app">
  <aside class="sb">
    <button class="sb-logo" onclick="go('home')"><i aria-hidden="true"></i><span>탄소중립도시<small>탄소중립도시 지원기구 · K-water</small></span></button>
    <div class="sb-grp">MENU</div>
    <div id="sbnav"></div>
  </aside>
  <div class="mainwrap">
    <div class="topbar">
      <div><div class="crumb" id="crumb"></div><h1 class="ptitle" id="ptitle"></h1><div class="psub" id="psub"></div></div>
      <div class="search">
        <div class="box">
          <input id="q" type="search" placeholder="검색 (예: 당진, 기본계획, 제29조)" oninput="onSearch(this.value)" aria-label="검색">
          <span class="go" aria-hidden="true"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#98A2B3" stroke-width="2.4" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21"/></svg></span>
        </div>
        <button class="pill" id="clr" style="display:none" onclick="clearSearch()">지우기</button>
      </div>
    </div>
    <main id="main"></main>
    <footer>© 국가 탄소중립도시 지원기구 K-water. All rights reserved.</footer>
  </div>
</div>

<script>
const IMG = {nowon: "__IMG_NOWON__", dangjin: "__IMG_DANGJIN__"};

/* ───── 메뉴 구성 ───── */
const MENU = [
  ["cn","탄소중립",[["intro","탄소중립 소개"],["vision","비전 및 전략"]]],
  ["city","탄소중립도시",[["smart","스마트 그린도시"],["green","탄소중립 그린도시"],["pilot","탄소중립 선도도시"]]],
  ["org","탄소중립도시 지원기구",[["about","기구 소개"]]],
  ["law","법체계 및 계획",[["act","탄소중립기본법 · 시행령"],["plan","관련 계획"]]],
  ["prog","용역 공정관리",[["status","공정 현황"],["tasks","세부 공정표"]]],
  ["look","돋보기",[["policy","국내외 정책 동향"],["energy","분산에너지"],["faq","탄소중립 궁금증"]]]
];
const ML = {}, SL = {};
MENU.forEach(m => { ML[m[0]] = m[1]; m[2].forEach(s => SL[m[0]+":"+s[0]] = s[1]); });
SL["law:decree"] = SL["law:act"];   // 시행령 내용은 "탄소중립기본법 · 시행령" 화면에 함께 표시

/* ───── 내용 데이터: [메뉴, 하위메뉴, 구분, 제목, 내용, 주요사업, 위탁내용] ───── */
const D = [
["cn","intro","개념","탄소중립이란?","사람의 활동으로 배출한 온실가스의 양과 숲·기술 등으로 흡수·제거한 양을 같게 만들어 순배출을 0(Net-Zero)으로 하는 것입니다."],
["cn","intro","용어","온실가스에는 어떤 것이 있을까?","이산화탄소(CO₂), 메탄(CH₄), 아산화질소(N₂O), 수소불화탄소(HFCs), 과불화탄소(PFCs), 육불화황(SF₆) 6가지를 6대 온실가스라고 하며, 이산화탄소 환산량(CO₂eq)으로 합산해 관리합니다."],
["cn","intro","도시","왜 도시인가?","사람과 경제 활동이 모이는 도시에서 에너지 소비와 온실가스 배출 대부분이 발생합니다.\n도시별 배출 특성에 맞춘 감축 전략이 탄소중립 실현의 핵심입니다."],
["cn","intro","탄소중립도시","탄소중립도시란?","탄소중립 관련 계획 및 기술 등을 적극 활용하여 탄소중립을 공간적으로 구현하는 도시입니다(탄소중립기본법 제29조)."],

["cn","vision","비전","2050 탄소중립 실현","2020년 10월 2050 탄소중립을 선언했고, 탄소중립기본법(2022.3 시행)으로 법적 목표가 되었습니다."],
["cn","vision","2030 목표","2030 국가 온실가스 감축목표(NDC)","2018년 대비 40% 감축(시행령 제3조)"],
["cn","vision","2035 목표","2035 국가 온실가스 감축목표(NDC)","2018년 대비 53~61% 감축(2025.11 국무회의 의결)"],
["cn","vision","전략 · 전력","재생에너지 확대","재생에너지 보급 확대와 석탄발전 감축"],
["cn","vision","전략 · 산업","산업 탈탄소화","연료·원료의 탈탄소화와 저탄소 제품 생산"],
["cn","vision","전략 · 건물","제로에너지 건축","제로에너지 건축과 그린 리모델링 확산, 열 공급의 전기화"],
["cn","vision","전략 · 수송","무공해차 전환","전기·수소차 보급 확대(신차 기준 2030년 40%, 2035년 70%)"],
["cn","vision","전략 · 도시","탄소중립도시 조성","스마트 그린도시 → 탄소중립 그린도시 → 탄소중립 선도도시 3단계로 도시 단위 감축 모델 확산"],

["city","smart","개요","스마트 그린도시","환경질 및 기후회복력 개선을 목적으로 환경기술과 스마트기술을 더하여 도시의 환경체질을 개선하는 미래지향적 환경도시 조성"],
["city","smart","선정 지역","종합선도형·문제해결형 25개 도시","종합선도형 5곳(상주, 화성, 김해, 전주, 강진, 도시별 167억원), 문제해결형 20곳(도시별 100억원) 선정"],
["city","smart","K-water 설계 및 공사 시행","상주","","생태계류, 소규모 메가스테이션, 클린로드, 쿨링포그 등","전체 사업의 설계 및 시공 (167억원, 수변기획처 및 구미사업단)"],
["city","smart","K-water 설계 및 공사 시행","장흥","","수열네트워크 구축 및 공공시설 공급, 수생태계 모니터링","수열 네트워크(하우스시범단지 및 공공시설) 설계·시공 (47억원, 영섬본부)"],
["city","smart","K-water 설계 및 공사 시행","장수","","ICT 기반 탄소저감 아울숲 및 스마트 쉘터 조성","스마트 수질 측정시스템 및 스마트 미터링 구축 설계·시공 (44억원, 동화권지사)"],
["city","green","개요","탄소중립 그린도시","2050 탄소중립 사회로의 전환에 맞춰 탄소중립도시 선도모델을 제시하고 지역 중심의 이행·확산 기반 마련\n에너지전환, 흡수원 확충, 순환경제 촉진 등 탄소중립 정책을 공간적으로 계획·구현하는 도시"],
["city","green","추진현황","수원·충주","’22.4 공모선정(수원, 충주), 사업기간 ’22~’26, 각 400억원(국고 60%, 지방비 40%)\n’22.11 시행계획 수립용역 착수 → ’23.7 중간보고회 → ’24.3~ 사업계획 승인, 기본·실시설계 진행"],
["city","green","공모 제안 기준","환경부 공모 제안 사업내용","① 탄소중립 기반구축: 에너지전환, 흡수원 확대, 자원순환 촉진, 기후변화 적응\n② 사회전환 프로그램: 조례·지침 제·개정, 주민협약, 리빙랩 등 생활행태 개선\n③ 연계사업의 발굴·연계: 지자체 및 중앙부처 사업과 연계"],
["city","pilot","개념","탄소중립 선도도시","탄소중립 기술을 기반으로 탄소를 저감·흡수하여 효율적으로 탄소중립을 구현 또는 지향하도록 선도적으로 조성하는 도시\n개별 감축사업의 집합이 아니라, 지역 내 계획된 모든 사업(정부지원·지자체·민간협력)의 연계성을 극대화하고 누락된 사업을 발굴해 추가 감축 효과 창출"],
["city","pilot","추진경위","선도도시 추진경위","’23 예비후보지 선정(39개소)\n’24 공모·선정(10개소)\n’25 제주, 노원, 당진, 보령 4개소 기본계획 수립\n’26 4개소 실시설계 및 1개소(구미) 기본계획 수립 추진 중"],
["city","pilot","도시 유형","유형별 선도모델","노후주거지 효율화(노원구) · 탈석탄 전환(당진·보령) · 풍부한 재생에너지(제주) · 노후산단(구미)\n건물, 수송, 농축산, 폐기물, 흡수원 등 지자체 관리권한 부문 위주 구성(관리권한 배출량은 전국 평균 약 43.5%)"],

["org","about","2022.12","국가 탄소중립도시 지원기구 지정","탄소중립기본법 제29조에 따라 K-water는 2022년 12월 국가 탄소중립도시 지원기구로 지정되었습니다.\n선도도시 사업 등 탄소중립도시 관련 국가 정책지원 업무를 수행하고 있습니다."],
["org","about","지정 현황","7개 지원기구","K-water(한국수자원공사) · 한국임업진흥원 · 국토연구원 · 건축공간연구원 · 한국건설기술연구원 · 한국국토정보공사(LX) · 한국환경연구원"],
["org","about","주요 역할","정부사업 전 주기 지원","• 스마트 그린도시(1단계)·탄소중립 그린도시(2단계) 성과평가, 사업비 정산, 사업계획 변경 검토\n• 탄소중립 선도도시(3단계) 선정 절차, 대상지 기본계획 수립\n• 주요 사항 의결 및 효율적 사업 추진을 위한 민관협의체 운영·관리"],
["org","about","3단계 시범사업","스마트 그린도시 → 탄소중립 그린도시 → 탄소중립 선도도시","1단계 스마트 그린도시(’21~): 도시 기후변화 대응, 대상지별 100~167억원, 아파트 단지 규모\n2단계 탄소중립 그린도시(’22~’25): 근린단위 탄소감축 이행체계 구축, 대상지별 400억원, 인구 1~2만 근린생활권\n3단계 탄소중립 도시(’26~): 도시단위 탄소감축 본격 이행, 대상지별 1천억원 이상, 도시 단위"],


["law","act","대상 법률","기후위기 대응을 위한 탄소중립ㆍ녹색성장 기본법","법률 제18469호(2021.9.24. 공포). 제5장 온실가스 감축 시책 중 탄소중립도시 지원기구 관련 조항"],
["law","act","제29조 제1항","탄소중립도시 조성 정책 수립·시행","국가와 지방자치단체는 탄소중립 관련 계획 및 기술 등을 적극 활용하여 탄소중립을 공간적으로 구현하는 도시(탄소중립도시)를 조성하기 위한 정책을 수립·시행하여야 한다."],
["law","act","제29조 제2항","탄소중립도시의 지정","정부는 각 호의 사업을 시행하고자 하는 도시를 직접 또는 지방자치단체의 장의 요청을 받아 탄소중립도시로 지정할 수 있다."],
["law","act","제29조 제3항","사업 계획의 수립·시행","제2항에 따라 지정된 탄소중립도시를 관할하는 지방자치단체의 장은 탄소중립도시 조성 사업 계획을 수립·시행하여야 한다."],
["law","act","제29조 제4항","비용 보조","정부는 탄소중립도시 조성 사업의 시행을 위하여 필요한 비용의 전부 또는 일부를 보조할 수 있다."],
["law","act","제29조 제5항","지원기구의 지정","정부는 제3항에 따른 사업 계획의 수립·시행 및 이행점검, 조사·연구 등을 수행하기 위하여 공공기관 중 대통령령으로 정하는 기관을 지원기구로 지정할 수 있다."],
["law","act","제29조 제6항","탄소중립도시 지정 취소","정부는 제2항에 따라 지정된 탄소중립도시가 대통령령으로 정하는 지정기준에 맞지 아니하게 된 경우에는 그 지정을 취소할 수 있다."],
["law","act","제29조 제7항","대통령령 위임","제2항부터 제6항까지의 규정에 따른 탄소중립도시의 지정 및 지정취소, 조성 사업 계획의 수립·시행, 지원기구의 지정 및 지정취소 등에 관하여 필요한 사항은 대통령령으로 정한다."],
["law","act","제80조 제2호","청문(지원기구 지정취소)","제29조제7항에 따른 지원기구의 지정취소를 하려는 경우에는 청문을 하여야 한다."],

["law","decree","기준","시행령 조문 기준","2023.5.23. 개정본(대통령령 제33479호) 기준이며 이후 개정으로 부처명(환경부→기후에너지환경부) 등이 달라질 수 있음. 최신 조문은 국가법령정보센터에서 확인"],
["law","decree","제28조 제1항","공동 지정","환경부장관과 국토교통부장관은 법 제29조제2항에 따라 탄소중립도시를 공동으로 지정할 수 있다."],
["law","decree","제28조 제2항","의견 청취","직접 지정하려는 경우 관할 지방자치단체의 장 및 관계 중앙행정기관의 장의 의견을, 지방자치단체의 장 요청에 따라 지정하려는 경우 관계 중앙행정기관의 장의 의견을 들어야 한다."],
["law","decree","제28조 제3항","지정요청서","지정을 요청하려는 지방자치단체의 장은 ① 지정의 필요성과 조성목표 ② 시행 예정 사업 및 분야별 추진계획 ③ 관할구역의 여건 및 인프라 구축계획 ④ 재원조달계획 ⑤ 토지이용 등 도시계획에 관한 사항을 포함한 요청서를 두 장관에게 각각 제출해야 한다."],
["law","decree","제28조 제4항","지정 통보와 공고","지정한 경우 위원회에 보고한 후 지방자치단체의 장 및 관계 중앙행정기관의 장에게 지체 없이 통보하고, 사업 규모, 지정 사유, 사업 내용 및 추진기간을 두 부처 인터넷 홈페이지에 공고해야 한다."],
["law","decree","제28조 제5항","조성 사업 계획 포함사항","① 사업의 목표와 기간 ② 관련 여건 분석 ③ 탄소중립시·도계획 및 시·군·구계획과의 연계방안 ④ 광역도시계획·도시·군기본계획·도시·군관리계획과의 연계방안 ⑤ 재원조달방안"],
["law","decree","제28조 제6항","주민 의견 청취","지방자치단체의 장은 조성 사업 계획을 수립·시행하는 경우 미리 해당 지역 주민의 의견을 들어야 한다."],
["law","decree","제28조 제7항","지원기구 지정 대상 기관","한국수자원공사, 한국환경공단, 한국환경산업기술원, 국토교통과학기술진흥원, 한국토지주택공사, 한국국토정보공사, 한국임업진흥원, 정부출연연구기관, 과학기술분야 정부출연연구기관"],
["law","decree","제28조 제8항","지원기구 경비 지원","환경부장관과 국토교통부장관은 법 제29조제5항에 따라 지정된 지원기구의 업무 수행에 필요한 경비를 예산의 범위에서 지원할 수 있다."],
["law","decree","제28조 제9항","탄소중립도시 지정기준","① 법 제29조제2항 각 호의 사업 시행 추진 ② 탄소중립시·도계획 및 시·군·구계획과 사업의 연계성 확보 ③ 구체적이고 실현가능한 사업계획으로 감축목표 달성에 기여"],
["law","decree","제28조 제10·11항","지정 취소 절차","지정을 취소하려는 경우 미리 지방자치단체의 장 의견을 듣고, 취소 후 위원회 보고, 통보 및 홈페이지 공고(취소 사유, 지정일·취소일, 조성 위치와 사업 내용)"],
["law","decree","제28조 제12항","세부사항 고시","지정·지정취소와 조성 사업 계획의 수립·시행에 필요한 사항은 두 장관이 공동으로 정하여 고시한다."],
["law","decree","제74조 제20항","지원기구에 위탁하는 업무","법 제81조제2항에 따라 탄소중립도시의 지정 및 지정취소를 위한 조사·분석 및 검토 업무를 지원기구에 위탁하며, 수탁자와 위탁업무의 내용은 두 장관이 공동으로 고시한다."],

["law","plan","2023","제1차 국가 탄소중립 녹색성장 기본계획","2030 NDC 달성을 위한 부문별·연도별 감축 대책을 담은 법정 계획"],
["law","plan","2022.12 ~ 2030","탄소중립도시 조성","‘신성장 4.0 추진전략’(2022.12)에 따라 탄소중립도시 10개소 조성 추진\n2030년까지 선도도시 조성 목표"],
["law","plan","2024.8","헌법재판소 헌법불합치 결정","탄소중립기본법이 2031~2049년 감축목표를 규정하지 않은 점에 대해 헌법불합치 결정"],
["law","plan","2026.7 ~ 8","탄소중립기본법 개정안(범위형 목표)","2031~2049년 감축목표를 5년 단위 범위로 설정(2018년 대비): 2035년 53~61%, 2040년 69~80%, 2045년 84~90%\n구체적 수치는 대통령령으로 정하며, 2026.8 국회 기후특위 의결(본회의 통과·공포 여부는 확인 필요)"],

["look","policy","국내 · 2020.10","2050 탄소중립 선언","2020년 10월 2050 탄소중립 목표 선언"],
["look","policy","국내 · 2021.9","탄소중립기본법 제정·시행","기후위기 대응을 위한 탄소중립·녹색성장 기본법 제정(2021.9.24, 법률 제18469호), 2022.3 시행\n제29조에 탄소중립도시 지정 및 지원기구 지정 근거 마련"],
["look","policy","국내 · 2025.11","2035 NDC 확정","2035년 국가 온실가스 감축목표 2018년 대비 53~61%(2025.11 국무회의 의결)"],
["look","policy","국외 · 2015.12","파리협정 채택","지구 평균기온 상승을 산업화 이전 대비 2℃보다 훨씬 낮게 유지하고 1.5℃ 달성을 위해 노력, 각국은 5년 주기로 국가결정기여(NDC) 제출"],
["look","policy","EU · 2026.3","유럽 기후법 2040 목표","2040년 순배출량 1990년 대비 90% 감축을 법제화(2026.3 이사회 최종 승인)\n90% 중 국내 감축 85%, 국제 탄소배출권은 최대 5%까지 활용"],
["look","policy","EU · 2026","탄소국경조정제도(CBAM)","수입품에 내재된 탄소배출에 비용을 부과하는 제도로 2026년부터 본격 시행"],
["look","policy","EU · 2030","기후중립·스마트 도시 미션","2030년까지 유럽 100개 기후중립·스마트 도시 조성(2022.4 대상 도시 선정)"],
["look","policy","일본 · 2025.2","2035·2040 감축목표","2013년 대비 2035년 60%, 2040년 73% 감축(2025.2.18 발표)"],
["look","policy","중국","2060 탄소중립 목표","2030년 이전 탄소배출 정점, 2060년 이전 탄소중립 달성을 선언(2020.9)"],
["look","policy","미국","파리협정 탈퇴","2025.1 파리협정 탈퇴 의사를 통보했으며, 탈퇴는 통보 1년 후 발효"],
["look","policy","안내","자료 기준","2026.11 기준 정리한 내용이며 해외 정책과 개정 법령은 변경될 수 있어 공식 원문 확인 필요"],

["look","energy","개념","분산에너지란?","전력을 쓰는 곳(수요지) 가까이에서 생산해 그 지역에서 소비하는 에너지입니다.\n법에서는 40MW 이하의 모든 발전설비와 500MW 이하의 집단에너지 발전설비에서 생산하는 전기에너지를 분산에너지로 정하고 있습니다."],
["look","energy","필요성","왜 분산에너지인가?","대형 발전소에서 먼 곳까지 전기를 보내는 중앙집중형 전력시스템은 장거리 송전망 건설을 둘러싼 지역 갈등 등 한계가 있습니다.\n수요지 인근에서 생산하고 소비하는 지산지소(地産地消)형 시스템으로 이를 보완하고, 지역의 재생에너지 활용을 넓힐 수 있습니다."],
["look","energy","법률","분산에너지 활성화 특별법","2023년 6월 13일 제정, 2024년 6월 14일 시행\n지역 단위에서 전력의 생산·소비를 활성화하기 위한 분산에너지 정책의 근거 법률입니다."],
["look","energy","주요 제도","설치의무 · 전력계통영향평가 · 사업 등록","• 분산에너지 설치의무: 연간 20만MWh 이상 전력을 쓰는 시설, 100만㎡ 이상 도시개발사업\n• 전력계통영향평가: 계약전력 10MW 이상 전력사용시설\n• 분산에너지 사업 등록제도, 분산에너지사업에 대한 보조·융자 등"],
["look","energy","특화지역","분산에너지 특화지역(분산특구)","특화지역 안에서는 분산에너지 발전사업자와 전기사용자 사이의 전력 직접거래가 허용되고, 규제특례로 다양한 요금제와 전력 신산업 모델을 시험할 수 있습니다.\n2025년 부산, 전남, 제주, 경기 의왕, 경북 포항, 울산, 충남 서산 7곳이 지정되었습니다."],
["look","energy","2026 동향","분산특구 이행 지원","• 2026.2 지방정부·기업·한전·전력거래소·에너지공단이 참여하는 ‘분산특구 이행 추진단’ 출범\n• 2026.5 ‘커뮤니티 마이크로그리드형’ 특화지역 유형 신설을 위한 지침 개정 행정예고\n• 2026.9 AI 기반 분산에너지 특화지역 지원사업으로 제주 ‘에너지제로 마을’ 조성 착수"],
["look","energy","연계","탄소중립도시와 분산에너지","도시 안에서 재생에너지를 만들고 바로 쓰는 분산에너지는 탄소중립도시의 에너지 전환을 뒷받침합니다. 선도도시의 재생에너지 전환(당진·보령·제주 등) 사업과 연계해 검토할 수 있습니다."],
["look","faq","수송","휘발유차를 전기차·수소차로 바꾸면?","위 계산기로 내 차 기준 연간 감축량을 확인해 볼 수 있습니다.\n• 전기차: 주행 중 배출은 없지만 충전하는 전기를 만드는 과정에서 배출이 발생하며, 전력 구성에 따라 감축 폭이 달라집니다.\n• 수소차: 주행 중 배출은 물뿐이지만 수소를 만드는 방식(그레이·블루·그린)에 따라 배출이 크게 달라집니다."],
["look","faq","수송","대중교통·자전거·도보로 바꾸면?","같은 거리를 이동할 때 승용차보다 1인당 배출량이 낮으며, 가까운 거리일수록 감축 효과가 뚜렷합니다."],
["look","faq","전기","전기를 아끼면 탄소가 얼마나 줄까?","전기 1kWh를 쓸 때 대략 0.4~0.5kg의 이산화탄소가 배출되는 수준으로 알려져 있습니다(전력 구성에 따라 변동)."],
["look","faq","숲","나무 한 그루는 탄소를 얼마나 흡수할까?","수종·수령에 따라 다르지만 30년생 소나무 1그루가 연간 약 6.6kg의 이산화탄소를 흡수하는 것으로 자주 인용됩니다."],
["look","faq","소비","일회용품·음식물 쓰레기는 왜 탄소와 관련될까?","제품의 생산·운송·폐기 전 과정에서 온실가스가 배출되며, 음식물 쓰레기는 매립·부패 과정에서 메탄이 발생합니다."],
["look","faq","안내","자료 안내","계산기와 설명의 수치는 이해를 돕기 위한 참고용 가정값이며, 정확한 수치는 관계기관 발표 자료를 확인해야 합니다."]
].map(d => ({m:d[0], s:d[1], tag:d[2], h:d[3], p:d[4]||"", a:d[5]||"", b:d[6]||""}));

/* ───── 선도도시 ───── */
const CITIES = [
 {id:"nowon",name:"서울 노원구",img:IMG.nowon,vision:"82%를 뒤집는 도시, 인프라 없이 사람으로 줄이는 탄소",items:[["유형","노후주거지 효율화"],["중점 분야","건축물·수송: 건축물 에너지효율 개선 및 친환경 수송 확대"],["총사업비","1,084억원 · 30개 사업(신규 14개)"],["주요 사업","노원에너지제로주택 운영, 건물 에너지 통합관리 플랫폼 ‘제로빌’, 스마트 자전거도로, 도시형 태양광"]]},
 {id:"dangjin",name:"충남 당진",img:IMG.dangjin,vision:"4,000MW를 끄고 90만 톤을 켜는 탄소중립도시, 당진",items:[["유형","탈석탄 전환"],["중점 분야","에너지·산업공정: 신재생에너지 전환을 통한 산업구조 개선"],["총사업비","3조 5,468억원 · 64개 사업(신규 19개)"],["주요 사업","염해지 태양광 조성, 석문 풍력발전단지, 수소도시 조성, 친환경 수산종합단지"]]},
 {id:"boryeong",name:"충남 보령",img:"",vision:"1.3GW로 부는 탄소중립의 바람",items:[["유형","탈석탄 전환"],["중점 분야","에너지: 신재생에너지 생산 및 활용 고도화"],["총사업비","4조 9,765억원 · 44개 사업(신규 18개)"],["주요 사업","해상풍력 집적화단지, 청정블루수소플랜트, 갯벌생태계 복원, 탄소중립 힐링파크"]]},
 {id:"jeju",name:"제주특별자치도",img:"",vision:"자연으로 채우는 에너지, 관광으로 덜어내는 탄소, 기후중립 섬 제주",items:[["유형","풍부한 재생에너지"],["중점 분야","건축물·수송: 건축물 에너지효율 개선 및 친환경 수송체계 구축"],["총사업비","8조 9,905억원 · 74개 사업(신규 8개)"],["주요 사업","전기자동차 보급, 곶자왈 보호, 공공주도 육해상 풍력자원 개발, 탄소흡수지도 DB 구축"]]},
 {id:"gumi",name:"경북 구미",img:"",vision:"기본계획 수립 중(’26.4~’27.3)",items:[["유형","노후산단"],["구분","’26 신규 대상지"],["기본계획","’26.4.27 위탁용역 계약(기후부↔K-water, 2.9억원), ’26.7.13 외주용역 착수(~’27.5.8)"]]}
];


/* ───── 상태 ───── */
const S = {m:"home", s:"", q:"", city:"", km:"12000", eff:"12"};
const firstSub = (m) => { const x = MENU.find(t => t[0] === m); return x && x[2].length ? x[2][0][0] : ""; };
function go(m, s){ if (m === "law" && s === "decree") s = "act"; S.m = m; S.s = s || firstSub(m); S.q = ""; document.getElementById("q").value = ""; render(); window.scrollTo(0,0); }
function onSearch(v){ S.q = v; render(); }
function clearSearch(){ S.q = ""; document.getElementById("q").value = ""; render(); }

/* ───── 화면 그리기 ───── */
const fmt = (n) => Math.round(n).toLocaleString("ko-KR");
function rowHTML(r, withGo){
  return `<div class="row"><div class="tag">${r.tag}</div><div class="body">
    <h3>${r.h}</h3>${r.p ? `<p>${r.p}</p>` : ""}
    ${r.a ? `<div class="lbl">주요 사업내용</div><p>${r.a}</p>` : ""}
    ${r.b ? `<div class="lbl">K-water 위탁내용</div><p>${r.b}</p>` : ""}
    ${withGo ? `<button class="gomenu" onclick="go('${r.m}','${r.s}')">해당 메뉴로 이동</button>` : ""}
  </div></div>`;
}
const list = (m, s) => `<div class="panel">${D.filter(r => r.m === m && r.s === s).map(r => rowHTML(r)).join("")}</div>`;

function homeHTML(){
  const KPI = [
    ["2030 감축목표", "40%", "2018년 대비"],
    ["2035 감축목표", "53~61%", "2025.11 확정"],
    ["탄소중립 선도도시", "5곳", "노원·당진·보령·제주·구미"],
    ["선도도시 조성 목표", "10곳", "2030년까지"]
  ];
  const LINKS = [
    ["기후에너지환경부", "https://mcee.go.kr", "mcee.go.kr"],
    ["온실가스종합정보센터", "https://www.gir.go.kr", "www.gir.go.kr"],
    ["ORS 상쇄등록부", "https://ors.gir.go.kr/ors/", "ors.gir.go.kr"]
  ];
  return `<div class="kpis">${KPI.map(k => `<div class="kpi"><span>${k[0]}</span><b>${k[1]}</b><small>${k[2]}</small></div>`).join("")}</div>
    <div class="dash">
      <div class="dcard"><div class="dhead"><h3>탄소중립 선도도시</h3><button class="more" onclick="go('city','pilot')">자세히 보기 ›</button></div>
        ${GKEY ? `<div id="gmap" class="gmap" style="height:520px"></div>` : `<div class="homemap">${mapSVG()}</div>`}<p class="hint">지도에서 도시를 누르면 상세 내용으로 이동합니다.</p></div>
      <div class="dcard"><div class="dhead"><h3>관련 홈페이지</h3></div>
        ${LINKS.map(l => `<a class="lnk" href="${l[1]}" target="_blank" rel="noopener"><span><b>${l[0]}</b><small>${l[2]}</small></span><i aria-hidden="true">↗</i></a>`).join("")}
      </div>
    </div>`;
}


/* ───── 대한민국 지도 (위도·경도로 그림) ───── */
const KOREA = [[37.75,126.6],[37.95,126.7],[38.05,127.0],[38.3,127.3],[38.3,127.8],[38.35,128.1],[38.6,128.35],
 [38.2,128.6],[37.75,128.9],[37.45,129.15],[37.05,129.4],[36.6,129.45],[36.05,129.4],[36.08,129.57],[35.85,129.5],
 [35.5,129.45],[35.3,129.3],[35.1,129.1],[35.05,128.9],[35.0,128.6],[34.85,128.45],[34.95,128.1],[34.9,127.75],
 [34.7,127.6],[34.6,127.3],[34.5,127.0],[34.4,126.6],[34.3,126.5],[34.45,126.25],[34.8,126.4],[35.1,126.3],
 [35.4,126.45],[35.6,126.5],[35.95,126.6],[36.1,126.55],[36.4,126.5],[36.6,126.3],[36.85,126.2],[36.95,126.45],
 [37.0,126.8],[37.2,126.7],[37.45,126.6],[37.6,126.6]];
const JEJU = [[33.56,126.55],[33.52,126.85],[33.45,126.95],[33.3,126.85],[33.22,126.6],[33.25,126.25],[33.35,126.15],[33.45,126.25]];
const PIN = {nowon:[37.65,127.06,"r"], dangjin:[36.89,126.63,"l"], boryeong:[36.33,126.61,"l"], gumi:[36.12,128.34,"r"], jeju:[33.38,126.55,"r"]};
const px = (lat, lon) => [((lon - 125.6) * 80 + 70).toFixed(1), ((38.8 - lat) * 100 + 10).toFixed(1)];
const poly = (pts) => pts.map(p => px(p[0], p[1]).join(",")).join(" ");

function mapSVG(){
  const pins = CITIES.map(c => {
    const p = PIN[c.id], xy = px(p[0], p[1]), on = S.city === c.id, x = +xy[0], y = +xy[1];
    const w = c.name.length * 15 + 22, lx = p[2] === "l" ? x - 16 - w : x + 16;
    return `<g class="pin ${on ? "on" : ""}" role="button" tabindex="0" aria-label="${c.name}" onclick="pickCity('${c.id}')" onkeydown="if(event.key==='Enter')pickCity('${c.id}')">
      <circle cx="${x}" cy="${y}" r="${on ? 13 : 10}" class="dotc"/>
      <rect x="${lx}" y="${y - 15}" width="${w}" height="30" rx="15" class="lab"/>
      <text x="${lx + w / 2}" y="${y + 5}" text-anchor="middle">${c.name}</text></g>`;
  }).join("");
  return `<svg viewBox="0 0 440 610" class="kmap" role="img" aria-label="대한민국 지도: 탄소중립 선도도시 위치">
    <polygon points="${poly(KOREA)}" class="land"/><polygon points="${poly(JEJU)}" class="land"/>${pins}</svg>`;
}
/* ───── 구글 지도 (API 키가 있을 때) ───── */
const GKEY = "__GKEY__";
const CSSV = (n) => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
let gmap = null, gmarkers = {};
function pinIcon(on){
  return {path: google.maps.SymbolPath.CIRCLE, scale: on ? 11 : 9, fillColor: on ? CSSV("--acc") : CSSV("--p"),
          fillOpacity: 1, strokeColor: "#fff", strokeWeight: 3, labelOrigin: new google.maps.Point(0, -2.4)};
}
function pinLabel(name, on){ return {text: name, color: on ? CSSV("--acc") : CSSV("--p"), fontWeight: "700", fontSize: "14px"}; }
window.gm_authFailure = function(){
  const el = document.getElementById("gmap");
  if (el) el.innerHTML = '<div class="empty" style="margin:20px">구글 지도를 불러오지 못했습니다. API 키 설정을 확인해 주세요.</div>';
};
window.initMap = function(){
  const el = document.getElementById("gmap");
  if (!el || !window.google) return;
  gmap = new google.maps.Map(el, {center: {lat: 35.8, lng: 127.7}, zoom: 7, mapTypeControl: false, streetViewControl: false, fullscreenControl: true});
  gmarkers = {};
  CITIES.forEach(c => {
    const p = PIN[c.id], on = S.city === c.id;
    const m = new google.maps.Marker({position: {lat: p[0], lng: p[1]}, map: gmap, title: c.name, icon: pinIcon(on), label: pinLabel(c.name, on)});
    m.addListener("click", () => pickCity(c.id));
    gmarkers[c.id] = m;
  });
};
function loadGoogle(){
  if (window.google && window.google.maps) { initMap(); return; }
  if (document.getElementById("gscript")) return;
  const sc = document.createElement("script");
  sc.id = "gscript"; sc.async = true;
  sc.src = "https://maps.googleapis.com/maps/api/js?key=" + encodeURIComponent(GKEY) + "&callback=initMap&language=ko&region=KR";
  sc.onerror = window.gm_authFailure;
  document.head.appendChild(sc);
}

function pickCity(id){
  if (S.m === "home") { S.city = id; go("city", "pilot"); return; }
  S.city = S.city === id ? "" : id;
  const info = document.getElementById("cityinfo");
  if (gmap && info && document.getElementById("gmap")) {
    info.innerHTML = cityDetail();
    CITIES.forEach(c => { const on = S.city === c.id, m = gmarkers[c.id]; if (m) { m.setIcon(pinIcon(on)); m.setLabel(pinLabel(c.name, on)); } });
  } else render();
}

function cityDetail(){
  const c = CITIES.find(x => x.id === S.city);
  return c ? `<h3>${c.name}</h3><div class="lbl">비전</div><div class="vision">${c.vision}</div>
      <table class="it">${c.items.map(i => `<tr><th>${i[0]}</th><td>${i[1]}</td></tr>`).join("")}</table>
      ${c.img ? `<img class="cimg" src="${c.img}" alt="${c.name} 선도도시 구상도">` : ""}`
    : `<div class="empty">지도에서 지자체(노원구, 당진, 보령, 구미, 제주)를 눌러 확인해 보세요.</div>`;
}
function pilotHTML(){
  const map = GKEY ? `<div id="gmap" class="gmap"></div>` : mapSVG();
  return list("city","pilot") +
    `<div class="sec">탄소중립 선도도시</div>
    <div class="city"><div class="mapbox ${GKEY ? "wide" : ""}">${map}</div><div class="info" id="cityinfo">${cityDetail()}</div></div>`;
}

function calcHTML(){
  const km = Math.max(0, Number(S.km) || 0), eff = Math.max(1, Number(S.eff) || 12);
  const gas = km / eff * 2.3, ev = km / 5 * 0.43, h2 = km / 100 * 10;
  const bar = (kg, color, name, note) => `<div class="cr"><div class="n">${name}<small>${note}</small></div>
    <div class="track"><div class="fill" style="background:${color};width:${gas > 0 ? Math.min(100, kg / gas * 100) : 0}%"></div></div>
    <div class="v"><b style="font-size:18px">${fmt(kg)}</b> kg CO₂/년 <span style="color:var(--p);font-weight:700">${kg === gas || gas <= 0 ? "" : "▼ " + Math.round((1 - kg / gas) * 100) + "% 감축"}</span></div></div>`;
  return `<div class="calc">
    <div style="font-size:14px;font-weight:700;color:var(--p);letter-spacing:1px;margin-bottom:6px">탄소 감축 계산기</div>
    <h3 style="margin:0 0 18px;font-size:24px;font-weight:900">내 차를 바꾸면 1년에 탄소가 얼마나 줄까?</h3>
    <div style="display:flex;gap:20px;flex-wrap:wrap;margin-bottom:12px">
      <label>연간 주행거리 (km)<input type="number" min="0" value="${S.km}" onchange="S.km=this.value;setTimeout(render)"></label>
      <label>현재 휘발유차 연비 (km/L)<input type="number" min="1" step="0.5" value="${S.eff}" onchange="S.eff=this.value;setTimeout(render)"></label>
    </div>
    ${bar(gas,"#7C8DA0","휘발유차","현재 차량")}${bar(ev,"var(--p)","전기차","국내 전력 평균 가정")}${bar(h2,"var(--pl)","수소차","그레이 수소 가정")}
    <div class="msg">${gas > 0 ? `전기차로 바꾸면 연간 약 ${fmt(gas - ev)}kg, 수소차(그레이 수소)로 바꾸면 약 ${fmt(gas - h2)}kg의 이산화탄소를 줄일 수 있습니다. 전기차 기준 감축량은 30년생 소나무 약 ${fmt((gas - ev) / 6.6)}그루가 1년간 흡수하는 양과 비슷합니다.` : "주행거리를 입력해 주세요."}</div>
    <div class="note">계산 가정(참고용): 휘발유 1L당 2.3kg CO₂, 전기차 전비 5km/kWh, 전력 1kWh당 0.43kg CO₂, 수소차 100km/kg, 수소(그레이) 1kg당 10kg CO₂, 소나무 1그루 연 6.6kg 흡수. 주행 단계만 계산했습니다.</div>
  </div>`;
}

/* ═════ 용역 공정관리 (구미 선도도시 기본계획 용역) ═════ */
const PROG = __PROG__;
const PINFO = [
  ["용역명", "탄소중립 선도도시(구미) 기본계획 수립 용역"],
  ["계약", "2026.4.27 위탁용역 계약 (기후부 ↔ K-water, 2.9억원)"],
  ["용역기간", "2026.7.13 착수 ~ 2027.5.8"],
  ["기준일", PROG.date + " (공정보고 기준)"]
];
const WSUM = PROG.tasks.reduce((x, t) => x + t.w, 0) || 1;
const editBtn = () => `<div class="ptools"><span class="hint" style="margin:0">기준일 ${PROG.date} 공정보고 기준</span><a class="editbtn" href="${PROG.edit}" target="_blank" rel="noopener">공정표 수정</a></div>`;
const dd = (x) => new Date(x + "T00:00:00");
const clamp = (v) => Math.max(0, Math.min(100, v));
function planPct(t, d){ const a = dd(t.start), b = dd(t.end); if (d <= a) return 0; if (d >= b) return 100; return (d - a) / (b - a) * 100; }
function overall(d){
  const W = PROG.tasks.reduce((x, t) => x + t.w, 0) || 1;
  return { plan: PROG.tasks.reduce((x, t) => x + t.w * planPct(t, d), 0) / W,
           act: PROG.tasks.reduce((x, t) => x + t.w * clamp(t.actual), 0) / W };
}
function judge(plan, act){
  if (act >= 100) return ["완료", "done"];
  const g = act - plan;
  if (g >= -5) return ["정상", "ok"];
  if (g >= -10) return ["주의", "warn"];
  return ["지연", "bad"];
}
const span = () => ({ s: new Date(Math.min(...PROG.tasks.map(t => dd(t.start)))), e: new Date(Math.max(...PROG.tasks.map(t => dd(t.end)))) });
const f1 = (v) => (Math.round(v * 10) / 10).toFixed(1);
const ymd = (d) => `${d.getFullYear()}.${d.getMonth() + 1}.${d.getDate()}`;

function sampleNote(){
  return editBtn() + (PROG.sample ? `<div class="notice">지금은 <b>예시 데이터</b>로 보여주고 있습니다. 깃허브에 <b>구미_공정표.csv</b>를 올리면 실제 공정표로 바뀝니다.</div>` : "");
}

function sCurveSVG(){
  const {s, e} = span(), now = dd(PROG.date);
  const W = 760, H = 300, L = 46, R = 16, T = 16, B = 40, iw = W - L - R, ih = H - T - B;
  const X = (d) => L + (d - s) / (e - s) * iw, Y = (v) => T + ih - v / 100 * ih;
  const pts = []; let d = new Date(s);
  while (d < e) { pts.push(new Date(d)); d = new Date(d.getFullYear(), d.getMonth() + 1, 1); }
  pts.push(e);
  const plan = pts.map(p => `${X(p).toFixed(1)},${Y(overall(p).plan).toFixed(1)}`).join(" ");
  const hist = (PROG.hist || []).map(h => [dd(h.date), h.actual]).filter(h => h[0] <= now);
  const o = overall(now); hist.push([now, o.act]); hist.unshift([s, 0]);
  const act = hist.sort((a, b) => a[0] - b[0]).map(h => `${X(h[0]).toFixed(1)},${Y(h[1]).toFixed(1)}`).join(" ");
  const grid = [0, 25, 50, 75, 100].map(v => `<line x1="${L}" x2="${W - R}" y1="${Y(v)}" y2="${Y(v)}" class="gl"/><text x="${L - 8}" y="${Y(v) + 4}" text-anchor="end" class="ax">${v}%</text>`).join("");
  const xl = pts.slice(0, -1).map(p => `<text x="${X(p)}" y="${H - 14}" text-anchor="middle" class="ax">${String(p.getFullYear()).slice(2)}.${p.getMonth() + 1}</text>`).join("");
  const nx = X(now);
  return `<svg viewBox="0 0 ${W} ${H}" class="scurve" role="img" aria-label="계획 대비 실적 누적 공정률 그래프">
    ${grid}${xl}
    <line x1="${nx}" x2="${nx}" y1="${T}" y2="${T + ih}" class="today"/><text x="${nx + 6}" y="${T + 12}" class="ax">기준일</text>
    <polyline points="${plan}" class="lp"/><polyline points="${act}" class="la"/>
    <circle cx="${nx}" cy="${Y(o.act)}" r="5" class="pa"/>
  </svg>
  <div class="legend"><span><i class="k1"></i>계획 공정률</span><span><i class="k2"></i>실적 공정률</span></div>`;
}

function progStatusHTML(){
  const now = dd(PROG.date), o = overall(now), {s, e} = span();
  const j = judge(o.plan, o.act), gap = o.act - o.plan;
  const el = clamp((now - s) / (e - s) * 100), days = Math.max(0, Math.ceil((e - now) / 86400000));
  const late = PROG.tasks.filter(t => judge(planPct(t, now), t.actual)[1] === "bad" || judge(planPct(t, now), t.actual)[1] === "warn");
  const msg = j[1] === "ok" ? "계획 대비 정상적으로 진행되고 있습니다."
            : j[1] === "warn" ? "계획보다 다소 늦어지고 있어 확인이 필요합니다."
            : j[1] === "bad" ? "계획보다 크게 지연되고 있어 만회 대책이 필요합니다." : "모든 공정이 완료되었습니다.";
  return sampleNote() + `
    <div class="pstat ${j[1]}"><span class="badge ${j[1]}">${j[0]}</span><b>${msg}</b><span class="pgap">계획 대비 ${gap >= 0 ? "+" : ""}${f1(gap)}%p</span></div>
    <div class="kpis">
      <div class="kpi"><span>계획 공정률</span><b>${f1(o.plan)}%</b><small>기준일 ${PROG.date}</small></div>
      <div class="kpi"><span>실적 공정률</span><b>${f1(o.act)}%</b><small class="${gap < -5 ? "neg" : ""}">${gap >= 0 ? "+" : ""}${f1(gap)}%p</small></div>
      <div class="kpi"><span>기간 경과율</span><b>${f1(el)}%</b><small>${ymd(s)} ~ ${ymd(e)}</small></div>
      <div class="kpi"><span>남은 기간</span><b>${days}일</b><small>준공 ${ymd(e)}</small></div>
    </div>
    <div class="dash">
      <div class="dcard"><div class="dhead"><h3>누적 공정률 (S-커브)</h3></div>${sCurveSVG()}</div>
      <div class="dcard"><div class="dhead"><h3>용역 개요</h3></div>
        <table class="it">${PINFO.map(i => `<tr><th>${i[0]}</th><td>${i[1]}</td></tr>`).join("")}</table>
        <div class="dhead" style="margin-top:18px"><h3>확인이 필요한 공정</h3><button class="more" onclick="go('prog','tasks')">세부 공정표 ›</button></div>
        ${late.length ? late.map(t => { const p = planPct(t, now), jj = judge(p, t.actual);
          return `<div class="lrow"><span class="badge ${jj[1]}">${jj[0]}</span><span class="ln">${t.name}</span><span class="lv">계획 ${f1(p)}% · 실적 ${f1(t.actual)}%</span></div>`; }).join("")
          : `<p class="hint">지연되거나 주의가 필요한 공정이 없습니다.</p>`}
      </div>
    </div>
    <p class="hint">판정 기준: 실적이 계획보다 5%p 이내로 뒤처지면 정상, 5~10%p는 주의, 10%p 넘게 뒤처지면 지연. 계획 공정률은 각 공정의 시작·종료일과 기준일로 자동 계산하고, 전체 공정률은 가중치로 합산합니다.</p>`;
}

function progTasksHTML(){
  const now = dd(PROG.date), {s, e} = span();
  /* 10일 단위 칸(1~10일, 11~20일, 21~말일) 만들기 */
  const slots = []; let y = s.getFullYear(), m = s.getMonth(), k = s.getDate() <= 10 ? 0 : s.getDate() <= 20 ? 1 : 2;
  while (true) {
    const last = new Date(y, m + 1, 0).getDate();
    const a = new Date(y, m, k * 10 + 1), b = k < 2 ? new Date(y, m, k * 10 + 11) : new Date(y, m, last + 1);
    slots.push({a, b, y, m, label: (k + 1) * 10});
    if (b > e) break;
    k++; if (k > 2) { k = 0; m++; if (m > 11) { m = 0; y++; } }
  }
  const N = slots.length;
  const pos = (d) => {                       // 날짜 → 가로 위치(%)
    if (d <= slots[0].a) return 0;
    for (let i = 0; i < N; i++) { const t = slots[i]; if (d < t.b) return (i + (d - t.a) / (t.b - t.a)) / N * 100; }
    return 100;
  };
  const nextDay = (x) => new Date(dd(x).getTime() + 86400000);
  /* 머리글: 연도 / 월 / 일 */
  const grp = (key) => { const out = []; slots.forEach(t => { const kk = key(t); if (out.length && out[out.length - 1].k === kk) out[out.length - 1].n++; else out.push({k: kk, n: 1, t}); }); return out; };
  const years = grp(t => t.y).map(g => `<th colspan="${g.n}" class="gh">${g.k}년</th>`).join("");
  const mons = grp(t => t.y * 100 + t.m).map(g => `<th colspan="${g.n}" class="gh" title="${g.t.m + 1}월">${g.n > 1 ? String(g.t.m + 1).padStart(2, "0") + "월" : g.t.m + 1}</th>`).join("");
  const days = slots.map(t => `<th class="gd">${t.label}</th>`).join("");
  /* 본문: 장(단계)별로 묶기 */
  const groups = []; PROG.tasks.forEach(t => { if (groups.length && groups[groups.length - 1].p === t.phase) groups[groups.length - 1].list.push(t); else groups.push({p: t.phase, list: [t]}); });
  const nowX = pos(now);
  const body = groups.map(g => g.list.map((t, i) => {
    const p = planPct(t, now), j = judge(p, t.actual);
    const a = pos(dd(t.start)), b = pos(nextDay(t.end)), aw = (b - a) * clamp(t.actual) / 100;
    return `<tr>
      ${i === 0 ? `<td class="gp" rowspan="${g.list.length}">${(g.p || "").replace(" ", "<br>")}</td>` : ""}
      <td class="gn">${t.name}</td>
      <td class="gc">${t.desc || ""}${t.note ? `<span class="gnote">${t.note}</span>` : ""}</td>
      <td class="gr"><b>${f1(t.actual)}%</b><small>계획 ${f1(p)}%</small><span class="badge ${j[1]}">${j[0]}</span></td>
      <td colspan="${N}" class="gcell"><div class="garea" style="--n:${N}">
        <div class="gplan" style="left:${a}%;width:${Math.max(b - a, .5)}%"></div>
        ${aw > 0 ? `<div class="gact" style="left:${a}%;width:${aw}%"></div>` : ""}
        <div class="gtoday" style="left:${nowX}%"></div>
      </div></td>
    </tr>`;
  }).join("")).join("");
  return sampleNote() + `
    <div class="gtitle"><b>■ 용역 예정공정 대비 과업 추진현황</b><span>(기준일 ${PROG.date.replace(/-/g, ".")})</span>
      <span class="glegend"><i class="lg1"></i>계획<i class="lg2"></i>실적<i class="lg3"></i>기준일</span></div>
    <div class="dcard gwrap">
      <table class="gtable" style="--slot:28px">
        <colgroup><col style="width:72px"><col style="width:158px"><col style="width:210px"><col style="width:78px">${slots.map(() => `<col>`).join("")}</colgroup>
        <thead>
          <tr><th rowspan="4" colspan="2">구 분</th><th rowspan="4">내 용</th><th rowspan="4">공정률</th><th colspan="${N}" class="gh">추진계획 및 현황</th></tr>
          <tr>${years}</tr><tr>${mons}</tr><tr>${days}</tr>
        </thead>
        <tbody>${body}</tbody>
      </table>
    </div>
    <p class="hint">회색 막대는 계획 기간, 파란 선은 실적 공정률만큼의 진행 구간, 빨간 점선은 기준일입니다. 칸은 10일 단위(10·20·30일)입니다.</p>`;
}

/* ═════ 돋보기: 블로그 글 형식 ═════ */
const POSTS = {
  policy: {cat: "탄소중립 정책", title: "국내외 탄소중립 정책, 한눈에 정리해 봤어요",
           lead: "2050 탄소중립 선언부터 2035 감축목표, 그리고 EU·일본·중국·미국의 최근 흐름까지. 꼭 알아둘 국내외 정책을 시간 순서로 정리했습니다.",
           tags: ["탄소중립", "NDC", "탄소중립기본법", "파리협정", "CBAM"], c1: "#0C4A6E", c2: "#0EA5E9"},
  energy: {cat: "에너지 전환", title: "분산에너지, 우리 동네에서 만들고 바로 쓰는 전기",
           lead: "멀리서 끌어오는 전기 대신 가까이에서 만들어 쓰는 분산에너지. 개념부터 특별법, 분산특구, 2026년 최신 동향까지 차근차근 알아봅니다.",
           tags: ["분산에너지", "분산특구", "지산지소", "마이크로그리드", "재생에너지"], c1: "#14532D", c2: "#22C55E"},
  faq:    {cat: "생활 속 탄소중립", title: "탄소중립 궁금증 Q&A, 내 차를 바꾸면 탄소가 얼마나 줄까?",
           lead: "전기차·수소차로 바꾸면 얼마나 줄어들까? 나무 한 그루는 탄소를 얼마나 흡수할까? 계산기로 직접 확인해 보고 자주 묻는 질문도 함께 살펴보세요.",
           tags: ["탄소계산기", "전기차", "수소차", "생활속실천"], c1: "#7C2D12", c2: "#F59E0B"}
};
const POST_DATE = "2026. 12. 3.";
function blogBody(txt){
  const lines = (txt || "").split("\n");
  let html = "", list = [];
  const flush = () => { if (list.length) { html += `<ul>${list.map(l => `<li>${l}</li>`).join("")}</ul>`; list = []; } };
  lines.forEach(l => { if (l.trim().startsWith("•")) list.push(l.trim().slice(1).trim()); else { flush(); if (l.trim()) html += `<p>${l}</p>`; } });
  flush(); return html;
}
function blogHTML(sub){
  const P = POSTS[sub], rows = D.filter(r => r.m === "look" && r.s === sub);
  const mins = Math.max(1, Math.round(rows.reduce((x, r) => x + r.h.length + r.p.length, 0) / 500));
  const toc = rows.map((r, i) => `<li><a href="#sec${i}" onclick="document.getElementById('sec${i}').scrollIntoView({behavior:'smooth'});return false;">${r.h}</a></li>`).join("");
  const secs = rows.map((r, i) => `
    <section class="bsec" id="sec${i}">
      <div class="bkick">${r.tag}</div>
      <h2>${sub === "faq" ? "Q. " : ""}${r.h}</h2>
      ${sub === "faq" ? `<div class="bans"><b>A.</b><div>${blogBody(r.p)}</div></div>` : blogBody(r.p)}
    </section>${i < rows.length - 1 ? `<div class="bdiv" aria-hidden="true"><span></span><span></span><span></span></div>` : ""}`).join("");
  const others = Object.keys(POSTS).filter(k => k !== sub).map(k => `
    <button class="bother" onclick="go('look','${k}')"><span class="bthumb" style="background:linear-gradient(135deg,${POSTS[k].c1},${POSTS[k].c2})"></span>
      <span><small>${POSTS[k].cat}</small><b>${POSTS[k].title}</b></span></button>`).join("");
  return `<article class="blog">
    <div class="bcat">${P.cat}</div>
    <h1 class="btitle">${P.title}</h1>
    <div class="bauthor"><span class="bava" aria-hidden="true"></span><span><b>탄소중립도시 지원기구</b><small>${POST_DATE} · 읽는 데 약 ${mins}분</small></span></div>
    <div class="bcover" style="background:linear-gradient(135deg,${P.c1},${P.c2})"><span>${P.cat}</span><b>${P.title}</b></div>
    <p class="blead">${P.lead}</p>
    <div class="btoc"><b>이 글의 목차</b><ol>${toc}</ol></div>
    ${sub === "faq" ? `<div class="bcalc">${calcHTML()}</div>` : ""}
    ${secs}
    <div class="btags">${P.tags.map(t => `<span>#${t}</span>`).join("")}</div>
    <div class="bfoot"><span>이 글이 도움이 되었나요?</span><button class="blike" onclick="this.classList.toggle('on')">공감</button></div>
    <div class="bmore"><b>다른 글 보기</b>${others}</div>
  </article>`;
}

function contentHTML(){
  const k = S.m + ":" + S.s;
  if (S.m === "look") return blogHTML(S.s);
  if (k === "law:act") return `<div class="sec">기후위기 대응을 위한 탄소중립·녹색성장 기본법</div>${list("law","act")}
    <div class="sec">시행령</div>${list("law","decree")}`;
  if (k === "prog:status") return progStatusHTML();
  if (k === "prog:tasks") return progTasksHTML();
  if (S.m === "home") return homeHTML();
  if (k === "city:pilot") return pilotHTML();
  if (k === "look:faq") return calcHTML() + list("look","faq");
  return list(S.m, S.s);
}

function searchHTML(q){
  const key = q.toLowerCase();
  const pool = D.concat(CITIES.map(c => ({m:"city", s:"pilot", tag:"선도도시", h:c.name, p:"비전: " + c.vision + "\n" + c.items.map(i => i[0] + ": " + i[1]).join("\n")})));
  const hits = pool.filter(r => [ML[r.m], SL[r.m+":"+r.s], r.tag, r.h, r.p, r.a, r.b].join(" ").toLowerCase().includes(key));
  let html = `<p class="psub" style="margin:-10px 0 18px">‘${q}’ 검색 결과 ${hits.length}건</p>`;
  if (hits.length) html += `<div class="panel">${hits.map(r => rowHTML(Object.assign({}, r, {tag: ML[r.m] + " › " + SL[r.m+":"+r.s] + "<br>" + r.tag}), true)).join("")}</div>`;
  if (!hits.length) html += `<div class="empty">일치하는 내용이 없습니다. 다른 검색어를 입력해 보세요.</div>`;
  return html;
}

function render(){
  const q = S.q.trim(), searching = q.length > 0;
  document.getElementById("clr").style.display = searching ? "" : "none";

  /* 왼쪽 메뉴: 선택한 큰 분류의 세부메뉴가 펼쳐짐 */
  const home = `<button class="sb-it ${!searching && S.m === "home" ? "on" : ""}" onclick="go('home')">홈</button>`;
  document.getElementById("sbnav").innerHTML = home + MENU.map(m => {
    const open = !searching && S.m === m[0];
    return `<button class="sb-it ${open ? "on" : ""}" onclick="go('${m[0]}')"><span>${m[1]}</span><span class="car">${open ? "▾" : "▸"}</span></button>
      ${open ? `<div class="sb-subs">${m[2].map(x => `<button class="sb-sub ${S.s === x[0] ? "on" : ""}" onclick="go('${m[0]}','${x[0]}')">${x[1]}</button>`).join("")}</div>` : ""}`;
  }).join("");

  const crumb = document.getElementById("crumb"), title = document.getElementById("ptitle"), sub = document.getElementById("psub");
  const main = document.getElementById("main");
  if (searching) {
    crumb.textContent = "통합 검색"; title.textContent = "검색 결과"; sub.textContent = "";
    main.innerHTML = searchHTML(q); return;
  }
  if (S.m === "home") {
    crumb.textContent = ""; title.textContent = "탄소중립도시 한눈에 보기"; sub.textContent = "국가 탄소중립도시 지원기구 · K-water";
    main.innerHTML = homeHTML();
    gmap = null;
    if (GKEY && document.getElementById("gmap")) loadGoogle();
    return;
  }
  const menu = MENU.find(m => m[0] === S.m);
  crumb.textContent = "홈 › " + menu[1] + " › " + SL[S.m + ":" + S.s];
  title.textContent = SL[S.m + ":" + S.s]; sub.textContent = "";
  main.innerHTML = contentHTML();
  gmap = null;
  if (GKEY && document.getElementById("gmap")) loadGoogle();
}
render();
</script>
</body>
</html>
"""

# 구글 지도 API 키: 스트림릿 Settings › Secrets 에 GOOGLE_MAPS_API_KEY 로 저장
try:
    GOOGLE_KEY = st.secrets.get("GOOGLE_MAPS_API_KEY", "")
except Exception:
    GOOGLE_KEY = ""

# ═════════════════════════════════════════════
# 용역 공정관리 데이터 (구미 선도도시 기본계획 용역)
#  - 구미_공정표.csv   : 단계,세부공정,내용,시작일,종료일,가중치,실적공정률,비고
#  - 구미_공정설정.csv : 항목,값   (기준일)
#  - 구미_공정실적.csv : 기준일,실적공정률   (월별 누적 실적, 없어도 됨)
#  - 파일이 없으면 아래 기본값(’26.11.10. 공정보고표 기준)을 사용합니다.
#  - 화면의 [공정표 수정] 버튼으로 들어가 표에서 직접 고칠 수 있습니다.
# ═════════════════════════════════════════════
APP_URL = "https://r8cpzw67qqn5lf2ts35yxr.streamlit.app"   # 내 스트림릿 앱 주소
GITHUB_REPO = "tnals9734/-"                               # 저장할 깃허브 저장소
GITHUB_BRANCH = "main"

TASK_FILE, SET_FILE, HIST_FILE = "구미_공정표.csv", "구미_공정설정.csv", "구미_공정실적.csv"
TASK_COLS = ["단계", "세부공정", "내용", "시작일", "종료일", "가중치", "실적공정률", "비고"]

DEFAULT_DATE = "2026-11-10"
DEFAULT_TASKS = [
    ["제1장 계획의 개요", "1.1 기본계획 수립의 배경 및 목적", "배경 및 목적 / 추진체계", "2026-07-13", "2026-07-31", 1, 100, ""],
    ["제1장 계획의 개요", "1.2 기본계획 수립 범위", "공간적, 시간적, 내용적 범위", "2026-07-13", "2026-07-31", 1, 100, ""],
    ["제2장 현황조사 및 분석", "2.1 관련 법·제도, 정책 및 계획", "관련 법·제도 현황 / 국내·외 탄소중립 정책 동향 / 탄소중립 관련 계획 현황 / 탄소중립 녹색성장 기본계획과의 정합성", "2026-08-01", "2026-09-30", 1, 100, ""],
    ["제2장 현황조사 및 분석", "2.2 국내·외 탄소중립 관련 동향 및 사례", "국내·외 동향 및 사례", "2026-08-01", "2026-09-30", 1, 100, ""],
    ["제2장 현황조사 및 분석", "2.3 구미시 여건 특성 분석", "인문·사회·경제적 특성 및 공간현황 분석 / 행정·조직·재정 여건 조사 및 분석", "2026-09-01", "2026-10-31", 1, 33, ""],
    ["제2장 현황조사 및 분석", "2.4 온실가스 배출현황 및 특성", "구미시 온실가스 배출현황 및 특성 분석 / 사업대상지·부문별 배출량 및 감축량 산정체계 / 생태·사회 경계 수준 진단", "2026-09-01", "2026-10-31", 1, 17, ""],
    ["제2장 현황조사 및 분석", "2.5 종합분석", "현황 종합분석 / SWOT·PESTEL 분석 / 녹색성장 기본계획 7개 배출 구조 / 사업대상지 배출특성 및 감축여건 종합분석", "2026-09-01", "2026-10-31", 1, 17, ""],
    ["제3장 기본계획 수립", "3.1 기본구상(안)", "선도도시 비전 및 추진전략 / 도시공간 유형별 특성분석 / 부문별 인벤토리 저감방안 / 핵심기술 및 사업화 모델 / 구미형 산업도시 탄소중립 모델", "2026-10-01", "2026-11-30", 1, 17, ""],
    ["제3장 기본계획 수립", "3.3 구미시 공모제안 사업 검토", "공모 개요 / 사업목표 및 중점 추진전략 / 기존 제안사업 추진현황 및 감축효과 재검토 / 제외·조정사업 검토 및 신규사업 발굴", "2026-09-01", "2026-10-31", 1, 100, ""],
    ["제3장 기본계획 수립", "3.4 선도도시 로드맵 반영 신규사업 결정검토", "신규사업 우선순위 선정 방향·평가기준·평가결과 / 기술·재무 개략타당성 및 사업화 가능성 검토", "2026-10-01", "2026-12-10", 1, 43, ""],
    ["제3장 기본계획 수립", "3.5 탄소중립 선도도시 공통사업", "추진배경 / 공통사업 개요 및 구미시 추진계획 / 탄소중립산단 대표모델 구축사업과의 차별화·연계방안 검토", "2026-11-01", "2026-12-31", 1, 0, ""],
    ["제3장 기본계획 수립", "3.6 탄소중립 선도도시 기본계획 총괄표", "공모 제안서 및 기본계획 비교 / 부문별 사업 총괄표 / 기대효과 / 신규사업 총괄표 / 사업별 감축량·실적 및 중복계상 검토", "2026-10-01", "2026-12-31", 1, 33, ""],
    ["제3장 기본계획 수립", "3.7 온실가스 감축 부문별 세부사업 계획", "7개 부문 세부 사업계획 / 산단–배후주거 연계 및 시민·기업 참여형 사업계획 구체화", "2026-10-01", "2026-12-31", 1, 11, ""],
    ["제4장 시행전략 수립", "4.1 사업 실행 로드맵", "사업추진 로드맵 작성 / 사업간 연계효과 분석 / 산단–도시 연계사업 추진체계 및 단계별 실행방안", "2026-12-11", "2027-02-28", 1, 0, ""],
    ["제4장 시행전략 수립", "4.2 재원조달 및 투자계획", "중장기 추진계획 / 사업 우선순위 및 추진방식 / 중장기 사업비·연차별 투자계획 / 민간참여 및 재원조달 방안", "2026-12-11", "2027-02-28", 1, 0, ""],
    ["제4장 시행전략 수립", "4.3 성과관리 및 확산방안", "성과지표(KPIs) 수립 / PMS 기반 사업관리방안 / 포털 구축방안 / MRV 기반 감축실적 검증 및 연계효과 정량화", "2027-02-01", "2027-03-31", 1, 0, ""],
    ["제5장 종합결론", "5.1 종합결론", "기본구상 종합 평가 / 기본계획 및 핵심사업 구성의 종합적 성과 / 시행전략 및 실행체계의 완성도 / 종합 결론", "2027-02-01", "2027-05-08", 1, 0, ""],
]


def read_csv(name):
    p = BASE_DIR / name
    if not p.exists():
        return None
    raw = p.read_bytes()
    text = ""
    for enc in ("utf-8-sig", "cp949"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    rows = [r for r in csv.reader(io.StringIO(text)) if any(c.strip() for c in r)]
    if rows and name == TASK_FILE and "내용" not in [c.strip() for c in rows[0]]:
        rows = [r[:2] + [""] + r[2:] for r in rows]   # 예전 양식(내용 칸 없음)도 읽기
    return rows[1:]  # 첫 줄(제목줄) 제외


def num(x):
    try:
        return float(str(x).replace("%", "").replace(",", "").strip())
    except ValueError:
        return 0.0


def day(x):
    return str(x).strip().replace(".", "-").replace("/", "-")[:10]


def load_tasks():
    rows = read_csv(TASK_FILE)
    if rows is None:
        return [list(r) for r in DEFAULT_TASKS]
    out = []
    for r in rows:
        r = (r + [""] * 8)[:8]
        if r[1].strip():
            out.append([r[0].strip(), r[1].strip(), r[2].strip(), day(r[3]), day(r[4]), num(r[5]) or 1, num(r[6]), r[7].strip()])
    return out


def load_date():
    rows = read_csv(SET_FILE) or []
    for r in rows:
        if len(r) >= 2 and r[0].strip() == "기준일" and r[1].strip():
            return day(r[1])
    return DEFAULT_DATE


def load_hist():
    rows = read_csv(HIST_FILE) or []
    return [[day(r[0]), num(r[1])] for r in rows if len(r) >= 2 and r[0].strip()]


def to_csv(header, rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(header)
    w.writerows(rows)
    return buf.getvalue().encode("utf-8-sig")


def save_file(name, data):
    """앱 폴더에 저장하고, 깃허브 토큰이 있으면 깃허브 저장소에도 저장(커밋)합니다."""
    (BASE_DIR / name).write_bytes(data)
    try:
        token = st.secrets.get("GITHUB_TOKEN", "")
    except Exception:
        token = ""
    if not token:
        return "local"
    import requests
    from urllib.parse import quote
    url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{quote(name)}"
    head = {"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"}
    old = requests.get(url, headers=head, params={"ref": GITHUB_BRANCH}, timeout=15)
    body = {"message": f"공정표 수정: {name}", "content": base64.b64encode(data).decode(), "branch": GITHUB_BRANCH}
    if old.status_code == 200:
        body["sha"] = old.json()["sha"]
    res = requests.put(url, headers=head, json=body, timeout=15)
    return "github" if res.status_code in (200, 201) else f"error {res.status_code}: {res.text[:200]}"


def edit_page():
    """공정표 수정 화면 (주소 뒤에 ?mode=edit)"""
    import pandas as pd
    from datetime import date

    st.title("구미 선도도시 용역 · 공정표 수정")
    st.link_button("← 홈페이지로 돌아가기", APP_URL)

    try:
        pw = st.secrets.get("EDIT_PASSWORD", "")
    except Exception:
        pw = ""
    if pw and st.text_input("수정 비밀번호", type="password") != pw:
        st.info("비밀번호를 입력하면 수정할 수 있습니다.")
        st.stop()

    def to_date(x):
        try:
            return date.fromisoformat(day(x))
        except ValueError:
            return None

    st.subheader("1. 기준일")
    ref = st.date_input("공정보고 기준일", value=to_date(load_date()) or date.today())

    st.subheader("2. 세부 공정표")
    st.caption("칸을 눌러 바로 고칠 수 있습니다. 맨 아래 빈 줄에 적으면 공정이 추가되고, 줄 왼쪽을 선택한 뒤 휴지통을 누르면 삭제됩니다.")
    df = pd.DataFrame(load_tasks(), columns=TASK_COLS)
    df["시작일"] = df["시작일"].map(to_date)
    df["종료일"] = df["종료일"].map(to_date)
    edited = st.data_editor(
        df, num_rows="dynamic", use_container_width=True, hide_index=True, key="tasks",
        column_config={
            "단계": st.column_config.TextColumn("단계", width="small"),
            "세부공정": st.column_config.TextColumn("세부공정", width="medium", required=True),
            "내용": st.column_config.TextColumn("내용", width="large"),
            "시작일": st.column_config.DateColumn("시작일", format="YYYY-MM-DD", required=True),
            "종료일": st.column_config.DateColumn("종료일", format="YYYY-MM-DD", required=True),
            "가중치": st.column_config.NumberColumn("가중치", min_value=0, step=1, help="공정의 중요도. 모두 같게 두면 공정별 비중이 같습니다."),
            "실적공정률": st.column_config.NumberColumn("실적공정률(%)", min_value=0, max_value=100, step=1),
            "비고": st.column_config.TextColumn("비고", width="medium"),
        },
    )

    st.subheader("3. 월별 누적 실적 (선택)")
    st.caption("S-커브 그래프의 실적선에 쓰입니다. 비워 두어도 됩니다.")
    hdf = pd.DataFrame(load_hist(), columns=["기준일", "실적공정률"])
    hdf["기준일"] = hdf["기준일"].map(to_date)
    hedited = st.data_editor(
        hdf, num_rows="dynamic", hide_index=True, key="hist",
        column_config={
            "기준일": st.column_config.DateColumn("기준일", format="YYYY-MM-DD"),
            "실적공정률": st.column_config.NumberColumn("누적 실적공정률(%)", min_value=0, max_value=100),
        },
    )

    def fmt(d):
        return d.isoformat()[:10] if pd.notna(d) and hasattr(d, "isoformat") else ""

    def txt(v):
        return "" if v is None or (not isinstance(v, str) and pd.isna(v)) else str(v).strip()

    def val(v, default):
        return default if v is None or pd.isna(v) else float(v)

    rows = []
    for _, r in edited.iterrows():
        if txt(r["세부공정"]) and fmt(r["시작일"]) and fmt(r["종료일"]):
            rows.append([txt(r["단계"]), txt(r["세부공정"]), txt(r["내용"]), fmt(r["시작일"]), fmt(r["종료일"]),
                         val(r["가중치"], 1), val(r["실적공정률"], 0), txt(r["비고"])])
    hrows = [[fmt(r["기준일"]), val(r["실적공정률"], 0)] for _, r in hedited.iterrows()
             if fmt(r["기준일"]) and r["실적공정률"] is not None and pd.notna(r["실적공정률"])]
    files = {
        TASK_FILE: to_csv(TASK_COLS, rows),
        SET_FILE: to_csv(["항목", "값"], [["기준일", fmt(ref)]]),
        HIST_FILE: to_csv(["기준일", "실적공정률"], hrows),
    }

    st.divider()
    if st.button("저장하기", type="primary"):
        results = {name: save_file(name, data) for name, data in files.items()}
        if all(v == "github" for v in results.values()):
            st.success("저장했습니다. 깃허브에도 저장되어 앱을 다시 시작해도 유지됩니다. 1~2분 뒤 홈페이지에 반영됩니다.")
        elif all(v == "local" for v in results.values()):
            st.warning("지금 실행 중인 앱에만 저장했습니다. 앱이 다시 시작되면 사라질 수 있으니, 아래 파일을 내려받아 깃허브에 올리거나 GITHUB_TOKEN을 설정해 주세요.")
        else:
            st.error(f"깃허브 저장 중 문제가 생겼습니다: {results}")
    st.caption("파일로 내려받기 (깃허브에 직접 올릴 때 사용)")
    c1, c2, c3 = st.columns(3)
    c1.download_button("구미_공정표.csv", files[TASK_FILE], file_name=TASK_FILE, mime="text/csv")
    c2.download_button("구미_공정설정.csv", files[SET_FILE], file_name=SET_FILE, mime="text/csv")
    c3.download_button("구미_공정실적.csv", files[HIST_FILE], file_name=HIST_FILE, mime="text/csv")


# ── 수정 화면이면 여기서 끝 ──
if st.query_params.get("mode") == "edit":
    edit_page()
    st.stop()

tasks = [{"phase": r[0], "name": r[1], "desc": r[2], "start": r[3], "end": r[4], "w": float(r[5]), "actual": float(r[6]), "note": r[7]}
         for r in load_tasks()]
hist = [{"date": d, "actual": v} for d, v in load_hist()]
PROG = {"tasks": tasks, "hist": hist, "date": load_date(), "sample": False, "edit": APP_URL + "/?mode=edit"}

# 스트림릿 기본 여백·메뉴 숨기기 → 화면 꽉 채우기
st.markdown(
    """
    <style>
    #MainMenu, footer, header, [data-testid="stToolbar"] {display: none !important;}
    .block-container {padding: 0 !important; max-width: 100% !important;}
    iframe {border: 0; display: block;}
    </style>
    """,
    unsafe_allow_html=True,
)

page = (
    PAGE.replace("__GKEY__", GOOGLE_KEY)
    .replace("__THEME__", THEME_CSS)
    .replace("__PROG__", json.dumps(PROG, ensure_ascii=False))
    .replace("__IMG_NOWON__", image_data("노원.jpg"))
    .replace("__IMG_DANGJIN__", image_data("당진.jpg"))
)

components.html(page, height=PAGE_HEIGHT, scrolling=True)

import streamlit as st
import pandas as pd
import numpy as np
from datetime import timedelta
from collections import Counter
import warnings
warnings.filterwarnings('ignore')

st.set_page_config(page_title="MAYA AI - Direct Sniper Engine", layout="wide")

st.title("MAYA AI 🦅: Direct Sniper Engine ⚡")
st.markdown("Aapke naye Master Logic par aadharit: **Koi recursive loop nahi!** Engine seedha aaj ki date par 5-Conditions lagayega aur Heera Timeframe nikalega. Redmi 12 ke liye ultra-fast optimized!")

# --- 1. Sidebar ---
st.sidebar.header("📁 Data Settings")
uploaded_file = st.sidebar.file_uploader("Upload CSV/Excel", type=['csv', 'xlsx'])
selected_end_date = st.sidebar.date_input("Calculation Date (T)")
max_limit = st.sidebar.slider("Elimination Limit", 2, 5, 4)

shift_order = ["DB", "SG", "FD", "GD", "ZA", "GL", "DS"]

@st.cache_data
def load_data(file_val):
    if file_val.name.endswith('.csv'): df = pd.read_csv(file_val)
    else: df = pd.read_excel(file_val)
    df['DATE'] = pd.to_datetime(df['DATE'], errors='coerce')
    df = df.sort_values(by='DATE').reset_index(drop=True)
    for col in shift_order:
        if col in df.columns: df[col] = pd.to_numeric(df[col], errors='coerce')
    return df

if uploaded_file is not None:
    try:
        df = load_data(uploaded_file)
        
        filtered_df = df[df['DATE'].dt.date <= selected_end_date].copy()
        if len(filtered_df) == 0: st.stop()
        
        target_date_next = selected_end_date + timedelta(days=1)
        st.info(f"📅 **Data Read Up To:** {selected_end_date.strftime('%d %B %Y')} | 🎯 **Target Date:** {target_date_next.strftime('%A, %d %B %Y')}")

        # --- CORE CACHED FUNCTIONS ---
        @st.cache_data
        def get_all_tiers_cached(past_tuple):
            scores = {n: 0 for n in range(100)}
            for days in range(1, min(46, len(past_tuple) + 1)):
                sheet = past_tuple[-days:]
                for num, freq in Counter(sheet).items(): scores[num] += freq * (1 + (1/days)) 
            ranked = sorted(range(100), key=lambda x: scores[x], reverse=True)
            return {'H': ranked[0:33], 'M': ranked[33:66], 'L': ranked[66:100]}

        def get_tier_name(num, tiers_dict):
            if num in tiers_dict['H']: return 'H'
            elif num in tiers_dict['M']: return 'M'
            elif num in tiers_dict['L']: return 'L'
            return 'FAIL'

        @st.cache_data
        def detect_player_load_trap(history_tuple):
            history_list = list(history_tuple)
            player_traps = []
            if len(history_list) < 2: return player_traps
            last_num = history_list[-1]
            prev_num = history_list[-2]
            player_traps.append((last_num + 1) % 100)
            player_traps.append((last_num - 1) % 100)
            player_traps.append(int(str(last_num).zfill(2)[::-1]))
            gap = last_num - prev_num
            player_traps.append((last_num + gap) % 100)
            for num, count in Counter(history_list[-5:]).items():
                if count >= 2: player_traps.append(num)
            return list(set(player_traps))

        # ==========================================
        # DIRECT 5-STAR SNIPER ENGINE
        # ==========================================
        @st.cache_data
        def get_direct_sniper_timeframe(history_tuple, dates_tuple, max_lookback=45):
            history_list = list(history_tuple)
            dates_list = list(dates_tuple)
            
            valid_tfs = []
            
            # Loop check only 45 times for TODAY (No recursive loops)
            for tf in range(1, min(max_lookback, len(history_list)-10)):
                
                def check_hit_for_day(day_idx):
                    pat = history_list[:day_idx][-tf:]
                    nxt = [history_list[:day_idx][k+tf] for k in range(len(history_list[:day_idx])-tf) if history_list[:day_idx][k:k+tf] == pat]
                    if not nxt: return False
                    top = Counter(nxt).most_common(1)[0][0]
                    td = get_all_tiers_cached(tuple(history_list[:day_idx]))
                    return get_tier_name(top, td) == get_tier_name(history_list[day_idx], td)

                # RULE 1: Kal Pass Hona Chahiye
                hit_yesterday = check_hit_for_day(len(history_list)-1)
                if not hit_yesterday: continue 

                # RULE 2: Parso Fail Hona Chahiye
                fail_count_before_pass = 0
                for back_day in range(2, 25): 
                    idx = len(history_list) - back_day
                    if idx < 15: break
                    if not check_hit_for_day(idx): fail_count_before_pass += 1
                    else: break
                
                if fail_count_before_pass == 0: continue 

                # RULE 3: No Double Big Fall
                if fail_count_before_pass >= 3:
                    idx_after_first_fall = len(history_list) - 1 - fail_count_before_pass - 1
                    prev_fail_count = 0
                    if idx_after_first_fall >= 15:
                        for back_day in range(idx_after_first_fall, 14, -1):
                            if not check_hit_for_day(back_day): prev_fail_count += 1
                            else: break
                    if prev_fail_count >= 3: continue 

                # Full History Stats for Rules 4 & 5
                hit_history = [check_hit_for_day(i) for i in range(15, len(history_list))]
                
                # RULE 4: Jan-Apr Score
                jan_apr_0_fail_score = 0
                for i in range(1, len(hit_history)):
                    if hit_history[i] and hit_history[i-1]: 
                        dt = dates_list[i + 15] 
                        if 1 <= dt.month <= 4:
                            jan_apr_0_fail_score += 1

                # RULE 5: Minimum Historical Max-Fail
                max_historical_fails = 0
                current_fails = 0
                for is_hit in hit_history:
                    if not is_hit:
                        current_fails += 1
                        if current_fails > max_historical_fails:
                            max_historical_fails = current_fails
                    else:
                        current_fails = 0

                valid_tfs.append({
                    'tf': tf,
                    'fails_before_pass': fail_count_before_pass,
                    'jan_apr_score': jan_apr_0_fail_score,
                    'max_hist_fails': max_historical_fails
                })

            # FALLBACK
            if not valid_tfs:
                return 15, 0, 0, 99 
            
            # SORTING RULE: Minimum historical fail first, then highest Jan-Apr score
            valid_tfs = sorted(valid_tfs, key=lambda x: (x['max_hist_fails'], -x['jan_apr_score']))
            best_match = valid_tfs[0]
            
            return best_match['tf'], best_match['fails_before_pass'], best_match['jan_apr_score'], best_match['max_hist_fails']

        def render_ank(nums, traps):
            nums = list(set(nums)); nums.sort()
            html = "<div style='display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px;'>"
            for n in nums:
                if n in traps:
                    bg = "#1a1a1a"; border = "#333"; font_c = "#555"; extra = "text-decoration: line-through;"
                else:
                    bg = "#00FF7F"; border = "#008000"; font_c = "black"; extra = ""
                html += f"<div style='background:{bg}; padding:10px; border-radius:8px; text-align:center; min-width:45px; border:2px solid {border}; box-shadow: 2px 2px 5px rgba(0,0,0,0.5); {extra}'>" \
                        f"<span style='font-size:20px; font-weight:bold; color:{font_c};'>{n:02d}</span></div>"
            html += "</div>"
            return html

        # --- SHIFT PROCESSING ---
        for shift in shift_order:
            if shift not in df.columns: continue
            
            shift_data = filtered_df[['DATE', shift]].dropna()
            history_today = shift_data[shift].astype(int).tolist()
            dates_today = shift_data['DATE'].tolist()
            
            if len(history_today) >= 60:
                st.markdown("---")
                st.subheader(f"🧩 Shift: {shift} (Direct Fast Mode ⚡)")

                with st.spinner(f"Super Fast Mode: Aaj ke liye 5 Conditions check ho rahi hain..."):
                    
                    today_tiers = get_all_tiers_cached(tuple(history_today))
                    player_trap_nums = detect_player_load_trap(tuple(history_today))
                    
                    # SEEDHA 5-CONDITION ENGINE RUN KARO (No recursive history tracking)
                    best_tf, fails_before, jan_score, max_historical_fail = get_direct_sniper_timeframe(tuple(history_today), tuple(dates_today), 45)

                    # Final Prediction Math
                    cur_pat = history_today[-best_tf:]
                    next_items = [history_today[i+best_tf] for i in range(len(history_today)-best_tf) if history_today[i:i+best_tf] == cur_pat]
                    
                    best_tier = 'H'
                    if next_items:
                        top_pred = Counter(next_items).most_common(1)[0][0]
                        best_tier = get_tier_name(top_pred, today_tiers)
                    
                    raw_green_level_nums = today_tiers[best_tier]
                    valid_play_nums = [n for n in raw_green_level_nums if n not in player_trap_nums]
                    
                    actual_row_next = df[df['DATE'].dt.date == target_date_next]
                    actual_val_next = int(actual_row_next.iloc[0][shift]) if not actual_row_next.empty and pd.notna(actual_row_next.iloc[0][shift]) else None
                    is_hit = (actual_val_next in valid_play_nums) if actual_val_next is not None else False

                # Format Dates for Display
                date_kal_pass = dates_today[-1].strftime('%d %b %Y')
                
                # UI DATE DISPLAY TEXT
                if fails_before > 0:
                    date_fail_start = dates_today[-1 - fails_before].strftime('%d %b %Y')
                    date_fail_end = dates_today[-2].strftime('%d %b %Y')
                    if fails_before == 1:
                        date_text = f"Yeh Timeframe <b>{date_fail_end}</b> ko (1 din) fail hone ke baad, kal <b>{date_kal_pass}</b> ko PAAS hua tha!"
                    else:
                        date_text = f"Yeh Timeframe <b>{date_fail_start}</b> se <b>{date_fail_end}</b> tak ({fails_before} din) lagatar fail hone ke baad, kal <b>{date_kal_pass}</b> ko PAAS hua tha!"
                else:
                    date_text = f"⚠️ (Fails-before 0 aaya hai matlab Sniper condition match nahi hui, default timeframe lagaya gaya hai)."

                # --- UI DISPLAY ---
                c_res, c_stat = st.columns([1, 2.5])
                with c_res:
                    if actual_val_next is not None:
                        m_color = "#28a745" if is_hit else "#FF4B4B"
                        st.markdown(f"<div style='background:{m_color}; padding:10px; border-radius:8px; text-align:center; color:white;'>"
                                    f"Match Result ({target_date_next.strftime('%d %b')}):<br><b style='font-size:26px;'>{actual_val_next:02d}</b><br>{'HIT! ✅' if is_hit else 'MISS ❌'}</div>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"<div style='background:#555; padding:10px; border-radius:8px; text-align:center; color:white;'>"
                                    f"Result ({target_date_next.strftime('%d %b')}):<br><b>Waiting...</b></div>", unsafe_allow_html=True)
                
                with c_stat:
                    st.markdown(f"<div style='border:2px solid #00FF7F; padding:10px; border-radius:8px; background:#00FF7F15; font-size:14px;'>"
                                f"<b style='color:#00FF7F; font-size:16px;'>🦅 DIRECT SNIPER INTELLIGENCE</b><br>"
                                f"<b>Selected Gear:</b> <code>{best_tf}-Din ka Timeframe</code><br><br>"
                                f"📅 <b>HISTORY MATCH:</b><br>"
                                f"<i>📌 {date_text}<br>"
                                f"❄️ Jan-Apr Score: <b>{jan_score} baar</b> direct paas.<br>"
                                f"🔥 <b>SABSE BADI BAAT:</b> Is timeframe ki poori history mein <b>sabse lamba fail sirf {max_historical_fail} din</b> gaya hai!</i><br>"
                                f"<hr style='margin:5px 0; border-top:1px solid #444;'>"
                                f"🥇 Final Prediction Tier: <b style='color:#00FF7F; font-size:18px;'>{best_tier}</b></div>", unsafe_allow_html=True)

                st.markdown(f"### 🔥 THE GREEN LEVEL (Valid: {len(valid_play_nums)} Nums):")
                st.markdown(render_ank(raw_green_level_nums, player_trap_nums), unsafe_allow_html=True)

        st.markdown("""<style>.block-container { padding-top: 6rem; }</style>""", unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Error: {e}")
          

"""Round 107 data: Yahoo daily bars for US-listed funds (ETFs) of countries, sectors, industries, bonds and commodities, and for stock indexes.
A fund holds many companies, so it cannot go bankrupt the way one stock can: the "today's winners" bias of the stock lists is small here.
The list was written before any price was looked at: every plain (not leveraged, not inverse, not volatility) fund in these groups that I know of.
Usage: python3 funds107.py <data folder> [group ...]"""
import os, sys, json, time
from concurrent.futures import ThreadPoolExecutor
HERE = os.path.dirname(os.path.abspath(__file__)); SP = os.path.dirname(HERE)
LISTS = {
 "us_broad": "SPY QQQ DIA IWM MDY IJH IJR VTI IWB IWF IWD IWN IWO IVE IVW RSP VTV VUG VB VO SDY DVY VIG SPLV USMV MTUM QUAL VLUE SCHD PKW FDN OEF IWC IWV IWR IWS IWP VBR VBK ONEQ SPYG SPYV PWB VYM HDV SPHB COWZ".split(),
 "us_sector": "XLB XLC XLE XLF XLI XLK XLP XLRE XLU XLV XLY VAW VDE VFH VIS VGT VDC VPU VHT VCR VOX VNQ IYR IYM IYE IYF IYJ IYW IYK IYC IDU IYH IYZ ICF RWR".split(),
 "us_industry": ("SMH SOXX IBB XBI KBE KRE KIE XHB ITB XRT XOP OIH XES XME GDX GDXJ SIL XSD XPH XTN XAR ITA PPA PPH IHI IHF IHE IGV IAI IEO IEZ PBW TAN ICLN FAN MOO LIT REMX COPX URA SLX WOOD CUT PHO PEJ PBJ JETS "
                 "HACK SKYY CIBR ROBO BOTZ ARKK IGE IGF NLR AMLP PAVE IYT KWEB REM MJ ESPO IGN SOCL QCLN CARZ").split(),
 "country": ("EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWT EWU EWW EWY EWZ EZA EZU EFA EEM VWO VEA VGK VPL VEU ILF EPP AAXJ FXI GXC MCHI ASHR CQQQ PGJ INDA EPI PIN INDY SMIN TUR RSX ECH EPU EPOL THD EIDO "
             "IDX EPHE VNM KSA QAT UAE ARGT GREK EIRL EIS NORW EDEN EFNL ENZL FEZ DXJ SCJ BRF EWX GMF AFK FM GXG EWGS EWUS KBA CNXT BKF EEMV EFAV IDV DEM DGS SCZ IEV IOO ACWI VT HEDJ EWZS NGE EGPT GAF").split(),
 "bond": "TLT IEF SHY TIP LQD HYG JNK EMB PCY MUB AGG BND TLH IEI BKLN MBB PFF CWB HYD VCIT VCLT BWX EDV PGX".split(),
 "commodity": "GLD IAU SLV USO BNO UNG DBC DBA DBB DBE DBO DBP DBS GSG PALL PPLT SGOL CORN WEAT SOYB CANE CPER UGA".split(),
 "currency": "FXE FXB FXY FXA FXC FXF UUP UDN CEW".split(),
 "index": ("^GSPC ^NDX ^RUT ^DJI ^VIX ^FTSE ^GDAXI ^FCHI ^N225 ^HSI ^AXJO ^AORD ^GSPTSE ^BVSP ^MXX ^KS11 ^KQ11 ^TWII ^BSESN ^NSEI ^JKSE ^KLSE ^STI ^NZ50 ^IBEX ^AEX ^SSMI ^OMX ^OMXC25 ^OMXH25 ^BFX ^ATX 000001.SS 399001.SZ ^MERV "
           "^TA125.TA ^CASE30 ^TASI.SR ^SET.BK PSEI.PS ^IPSA FTSEMIB.MI ^PSI20 PSI20.LS XU100.IS ^OSEAX ^OMXS30 IMOEX.ME ^IRX ^TNX").split()}
if __name__ == "__main__":
    sys.path.insert(0, os.path.join(SP, "edge26")); import yf
    out = sys.argv[1]; res = {}
    def one(a):
        g, s, d = a
        if os.path.exists(os.path.join(d, s + ".csv")): return g, s, "kept"
        for k in range(3):
            try: r = yf.daily(s, d); return g, s, (r["first"], r["rows"]) if r else None
            except Exception as e: err = str(e)[:60]; time.sleep(1.5 * (k + 1))
        return g, s, "ERR " + err
    jobs = []
    for g in (sys.argv[2:] or list(LISTS)):
        d = os.path.join(out, g); os.makedirs(d, exist_ok=True); jobs += [(g, s, d) for s in dict.fromkeys(LISTS[g])]
    with ThreadPoolExecutor(3) as ex:
        for g, s, r in ex.map(one, jobs): res.setdefault(g, {})[s] = r
    for g in res:
        ok = {s: r for s, r in res[g].items() if isinstance(r, tuple) or r == "kept"}; bad = [s for s in res[g] if s not in ok]
        print(f"{g:12s} {len(ok)} of {len(res[g])} | no data: {' '.join(bad)}", flush=True)
    json.dump(res, open(os.path.join(out, "fetched.json"), "w"), indent=1, default=str)

"""Round 108, step 4a: which failed large US companies does Yahoo still have prices for? Symbols from memory (bankruptcies, bank failures, collapses since 1998). Only counts and dates are printed."""
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "../edge26")); import yf
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.join(os.environ["RE_WORK"], "../r107/stocks/dead")
SYM = """LEHMQ LEHLQ LEHKQ LEH WAMUQ WMIH WMIHQ BSC FNMA FMCC CFC IDMCQ IMB CITGQ GMGMQ MTLQQ DPHIQ AAMRQ AMR LCC ENRNQ WCOEQ ADELQ KMRTQ NRTLQ EKDKQ CCTYQ BLOAQ CPNLQ MIRKQ SUNEQ BTUUQ ACIIQ ANRZQ WLTGQ LINEQ SDOCQ CHKAQ HTZGQ WLL WLLQ DNRCQ JCPNQ JCP SHLDQ RSHCQ PIRRQ FTRCQ WINMQ MNKKQ MNKTQ ENDPQ
SIVBQ SBNY FRCB BBBYQ RADCQ YELLQ WEWKQ REVRQ PRTYQ SAVEQ FLYYQ FSRNQ NKLAQ RIDEQ BIGGQ LKNCY TUPBQ EXPRQ CNCEQ OWENQ ABKFQ PMIR RDNAQ THMRQ NEWCQ NCEN AHMIQ TOUSQ FTLAQ GTATQ ESCRQ CJESQ PACDQ PQUEQ SFYWQ SWNKQ MPOAQ ATPAQ PMCSQ KIORQ EVEPQ SGYPQ AEGRQ NOVNQ CLVSQ AMYRQ INVTAQ PEARQ BURGQ LMFAQ
TWTR SI SICPQ SBNYP CUTRQ GTXCQ IHRTQ CMLSQ HOSSQ VALPQ SDRLF ICONQ CBLAQ PEIXQ WPGGQ GNCIQ ASNAQ TLRDQ SMRTQ FRANQ LKSDQ AVYAQ DBDQQ CXWQ VRMQQ SRNEQ ENDTQ AKRXQ TMSTQ APPHQ LCIDQ PROTQ BGFVQ TTCFQ AMRSQ ATHXQ IRBTQ WOLFQ SPWRQ NOVAQ SUNWQ MAXNQ LAZRQ CHPTQ PLUGQ CZOOQ GOEVQ ARVLF ELMSQ XOSQ PTRAQ VORBQ ASTRQ VLDR SFTGQ CVNAQ""".split()
def one(s):
    try: d = yf.daily(s, ROOT); return s, (d["rows"], d["first"], d["last"], d["name"]) if d and d["rows"] else None
    except Exception as e: return s, None
if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex: R = list(ex.map(one, SYM))
    ok = [(s, r) for s, r in R if r]; print(f"{len(SYM)} symbols asked, {len(ok)} with prices"); print("\n".join(f"{s:8s} {r[0]:6d} days {r[1]} to {r[2]}  {r[3]}" for s, r in ok))

"""Round 126 data: listed funds with a fixed number of shares (closed-end funds) in Britain, Australia and Canada, daily prices from Yahoo's public chart feed.
The lists were written from memory before any price was looked at: every such fund I know of, also closed ones (Yahoo drops most of the dead).   python3 fetch126.py   -> <RE_WORK>/../r126/<country>/<ticker>.csv"""
import os, sys, json, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../edge26")); import yf
L = {
 "uk": (".L", """FCIT SMT ATST WTAN BNKR MNKS MYI SAIN STS BUT CLDN RCP PNL CGT AGT HAN HANA BTEM EWI BGFD BGS BGEU BGUK SOI SCF SDP ATR SJG SCP SBO CTY EDIN MRCH MUT LWDB FGT TMPL DIG JCH JAM JFJ JAI JAGI JII JMG JMF JMI JEDT JETI JETG JESC JUSC JARA JCGI JEMI JRS JPS JMC JMO HFEL HHI HINT HSL HNE HEFT HOT LWI
   HRI PHI SST PAC IAT ANW AAS ABD AEI AIF DNE DIVI SLS SLPE SHRS ASL ASIT ASCI AIF AGIT BRSC BRWM BRCI BERI BRGE BRFI BRLA BRNA BRAI THRG MNL MTU MTE MAJE KPC LTI IVI IPU ICGT HVPE PIN NBPE PEY APAX OCI HGT EPIC EOT FEV FSV FCSS FAS FJV FEML TEM SIGT MIGO UEM EGL GPM CYN GCL BCPT BREI CREI SREI UKCM PCTN RGL API AEWU
   HICL INPP BBGI 3IN TRIG UKW NESF BSIF FSFL JLEN FGEN GCP SEQI GRID GSF ORIT GSEO DGI9 CORD NCYF HDIV CMPI CMPG MGCI BPCR TFIF RECI SWEF SMIF VSL FAIR BGLF NBMI STHS JGCI AXI CCPE CCPG CVCG BIOG IBT WWH BBH PCGH PCFT PCT ATT RTW VOF VEIL VNH IGC AIE AIGT NII ANII WKOF USA USF BGCG FCS FPEO FSFL FIF FRCL FTF
   GSS GVP GRP HHV HMV IEM IIT IMT IPE INV INVU IVPG IVPU IVPB IVPM JPE JPEL JZCP LAT LEI LMS LSC MCT MCP MGG MLK MNP MNTN MWY NAIT NAS NTV NTN OIT PCA PLI PSH PSDL PMGR PGIT RICA RIII RMMC RMDL RSE SCAM SCIN SEC SEFT SIHL SVI SWEF SCE SUPR SOHO TFG TIGT TLEI TMI TPT TRG TRY TSPI UIL UTL UTG VIP VPC WPC WWH XPP ADIG ASLI DEC2 ESCT EUT EAT ESO EFM JGC ALAI ASTO AT1 BEE BIPS BRW BSET CAT CDI CHI CLIG CIC CRS CTPE DAN DNDL DPA DRIP ELTA ELTI EFID ECWO EPG ERET FCI FCPT FPT GABI GAMA GHS GIF GPE GROW GSCT GOT HAST HAN HEIT HPI HSTN IBT ICON"""),
 "au": (".AX", """AFI ARG MLT AUI DUI WHF DJW AMH BKI CIN CAM CDM CDO WAM WAX WAA WLE WMI WGB WMA WAR WMX PL8 MFF PMC PAI PIA PIC PGF PGG APL TGF TOP HM1 FGX FGG FPC FPP SEC SNC NAC NSC NCC NGE KAT LRT LSF LSX OPH ACQ AIQ AIB AQF AYF BEL BAF BST BTI BHD CBC CIE CTN CYA CVF CD1 CD2 CD3 EAI EGI EGF EMF FSI GC1 GFL GVF HHY HIP IBC KBC MA1 MEC MIR MGF MHH MGG MXT MOT MOZ GCI KKC NBI PCI QRI
   OZG PAF PE1 PTF PVE QVE RF1 RG8 RYD SB2 SVS TEK TGG UPG VG1 VG8 VGI WDE WQG WIC ZER 8EC 8IH 8GI D2O ALF ALI AEG AGF AGM ACK AOD ASN AUP AWQ BAO BSN CUP CZG CYC ECL ENC FEI FOR GOW HFR HGL IPE IPC IOE LCE LEP MAE MMA MVT NAB NIF PAN PMH PGA SGI SOL TAL TCF TCG TCI THD URB USF VAN VEG VTS WEB WHI XRF YTM LF1 REV RCT PL3 IFT TLG WVS WGF KFE"""),
 "ca": (".TO", """CGI UNC EVT URB DFN DGS FTN FFN LFE BK LBS LCS SBC GDV PDV ENS PIC-A OSP PWI FTU DF SBN XTD YCM WFS ESP FAP PGI-UN MID-UN MDS-UN RAV-UN BUA-UN BGI-UN BSO-UN BRE CIQ-UN CDD-UN DRR-U GDG-UN HBL-UN IDR-UN MMP-UN MBN-UN OCV-UN PME SCW-UN SKG-UN SIN-UN TCT-UN TXT-UN UTE-UN UDA-UN VIP-UN WCM-A AVF-UN BFN-UN CTF-UN
   DTX-UN EIT-UN EFR-UN ENI-UN FHU-UN FIG FSB-UN FSL FTB-UN GCM-UN HHL HHU-UN HIG-UN HTA HUT-UN INC-UN INF-UN ITE-UN JFS-UN LSC-UN MFR-UN MGB-UN MIF-UN MMS-UN MNS MNT MPY-UN NIF-UN NRF-UN OGF-UN OIL-UN PBU-UN PBY-UN PCD-UN PFD-UN PFU-UN PRA-UN PRM RBN-UN RIB-UN RUM-UN SBI-UN SDA-UN SOP-UN SSF-UN SUA-UN TLF-UN TOF-UN TRF-UN TTY-UN UBL-UN UUU-UN
   UNO-UN USF-UN VBG-UN VTF-UN WLB-UN AMF-UN CEF CEF-A CEF-U PHYS PHS PSLV SVR-UN SVR-C ALB BMO-UN BSD-UN CBT-UN CIF CIX CRP-UN DIV DPS-UN ETG ETP FFI-UN GGF-UN IBG-UN LIF MVP NEW-A PAR-UN PGF-UN PMB-UN PTF-UN PUD-B RBS SCU SXP-UN TDS-B TUT-UN UST-A XCM"""),
}
if __name__ == "__main__":
    base = os.path.join(os.path.dirname(os.environ["RE_WORK"].rstrip("/")), "r126"); jobs = [(c, s, e) for c, (e, v) in L.items() for s in dict.fromkeys(v.split())]; res = {}
    def one(a):
        c, s, e = a; o = os.path.join(base, c); f = os.path.join(o, s + e + ".csv")
        if os.path.exists(f): return c, s, "kept"
        for z in range(3):
            try: r = yf.daily(s + e, o); return c, s, r and dict(name=r["name"], first=r["first"], last=r["last"], rows=r["rows"])
            except Exception as x: err = "ERR " + str(x)[:60]; time.sleep(2 * (z + 1))
        return c, s, err
    for c in L: os.makedirs(os.path.join(base, c), exist_ok=True)
    with ThreadPoolExecutor(3) as ex:
        for c, s, r in ex.map(one, jobs): res[f"{c}/{s}"] = r
    json.dump(res, open(os.path.join(base, "fetched.json"), "w"), indent=0); print({c: f"{sum(1 for k, r in res.items() if k.startswith(c + '/') and r and not str(r).startswith('ERR'))} of {sum(1 for k in res if k.startswith(c + '/'))}" for c in L}, "| errors:", [k for k, r in res.items() if str(r).startswith("ERR")][:10])

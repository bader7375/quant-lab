"""Round 114 data: US-listed closed-end funds. For each fund two Yahoo series: the price people pay (ticker T) and the worth of what is inside, published once a day (ticker X+T+X).
The list was written before any price was looked at: every US-listed closed-end fund I know of, also those merged or closed since (Yahoo drops most of the dead ones: see PREREG.md).
python3 fetch114.py <out folder>"""
import os, sys, json, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../edge26")); import yf
L = {
 "muni": """NEA NAD NVG NZF NUV NUW NIM NXP NXQ NXR NXC NXN NAC NAN NAZ NBB NCA NKX NMT NMS NMI NMZ NNY NOM NPV NQP NRK NUO NXJ NTX NID NIQ NEV NHA NPN NKG NMY NTC NPY NIO NQM NQS NQU NPI NPM NPT NPP NPF NMA NMO NMP NQI NIF NQC NQN NQJ NUM NUN NUC NUJ
   NFZ NKR NKL NVC NVX NVJ NVY NWF NXE NXI NXK NXM NXZ NYV NZH NZW NZX NRB NMCO NDMO BFK BFO BFZ BKK BKN BLE BLJ BNY BNJ BSD BSE BTA BTT BYM BZM BAF BBF BBK BPS BQH BHV MCA MEN MFL MFT MHD MHE MHN MIY MJI MPA MQT MQY MUA MUC MUE MUI MUJ MUS MVF MVT MYC MYD
   MYF MYI MYJ MYN MZA MNE MUH EVN EIM EVM ENX EIV EVY CEV EIA EIO EIP EMI EMJ EVJ EVO EVP ETX EOT PCQ PCK PMF PML PMX PNF PNI PYN PZC VKQ VGM VMO VTN VPV VCV VKI IIM IQI OIA VKL SBI MMU MTT MNP MHF VFL VCF VMM DSM LEO DMF KTF KSM AFB AYN AKP CXE CXH CMU MFM
   PMM PMO MAV MHI MIO FMN FPT DTF NBH NBO NBW MMD RMI RMM RMMZ RFM RFMZ DMB CCA HIE""",
 "bond": """PTY PCN PCM PHK PFN PFL PDI PCI PKO PDO PAXS RCS PGP PDX HIO HIX HYI PAI WIA WIW WEA IGI DMO GDO GFY EMD ESD EHI SBW BWG TLI JFR JRO JSD NSL JQC JGH JHB JHA JHY JEMD JLS JMM JMT NPCT JPT BHK BKT BLW BTZ BGT FRA BIT HYT EGF DSU HIS COY CYE HYV PSW PSY BNA BHD
   EVG EVF EVV EFR EFT EFF EHT EFL VBF VVR VTA VLT IHIT IHTA FAX FCO ACP FTF TEI GIM KHI KST KMM MMT MGF MIN MCR CIF PIM PPT PCF JHS JHI ERC EAD PPR BRW IRR IID DUC DHF GHY ISD SDHY PHT PHD HYB XFLT BGH MCI MPV KIO ARDC AFT AIF BSL BGX BGB CIK DHY DSL DBL DLY FINS
   EDF EDI EDD MSD MSY AWF ACG TSI TAI FDI MTS INSI PGZ FCT FMY FSD FHY FAM FTHY FEO NHS NRO NBB GBAB GOF GUG OPP RSF ECC EIC OXLC OCCI HFRO SPE JPI NCV NCZ ACV CBH AVK LCM CHI CHY CCD BCV ECF GCV MFD FIV EXD EFF DCF HHY HCF HLD HFRO RIV VBF WDI GFY""",
 "preferred": "JPC JPS JHP JTP HPF HPI HPS HTD HTY PDT FFC FLC PFD PFO DFP LDP PSF PTA FPF JDD JTD JTA JSN JLA JPZ JPG BPP",
 "equity": """ADX PEO GAM TY SOR CET USA ASG RVT RMT FUND BIF BTF STEW BLU BDJ BOE BGY BGR BME BMEZ BST BSTZ BUI BCX CII BIGZ BCAT ECAT ETV ETW ETY ETB ETJ ETG ETO EXG EOI EOS EVT GAB GDV GLU GUT GGT GRX GGN GNT GGZ GDL NFJ NIE AIO ZTR VGI ZF DSE DNP DPG UTG UTF RQI RNP RFI FOF
   INB DVM RLF IGR JRS JRI JCE BXMX DIAX SPXX QQQX JSN JPZ JLA AWP AOD AGD ASGI THQ THW HQH HQL THTA IAE IDE IGA IGD IHD GLV GLO GLQ CLM CRF CFP CHW CGO CSQ CPZ HIE FFA FEN FEI FIF FPL FMF FGB FDEU FAV MGU LGI LOR SCD CEM EMO CTR CBA RIT TDF EMF TRF MCN MSP GPM GGM GEQ GGE AGC NRGX
   KYN KED KYE KMF TYG NTG TTP NDP TPZ TYY TYN TEAF SRV SZC SRF GMZ GER NML NBXG CEN SMF JMF SMM BTO DDF DEX EOD ERH NHF NXDT DNI FXBY ASA CEF PHYS PSLV SPPP MXF MXE KF TWN SWZ CHN GCH JFC CAF CH JOF JEQ IIF IFN APB SGF TF TTF MAY IF EEA EUR GF NGF IRL SNF ITA OST BZF LAQ LBF LAM AF TKF ISL CEE RNE APF MSF IAF
   ABE GRR WPS TBLD NMAI LCM PGP AVK HFRO SABA BRT RGT RGI VGI CRF SPE NKG DHG ETF BQY BPK MZF"""}
if __name__ == "__main__":
    out = sys.argv[1]; res = {}; jobs = []; seen = set()
    for g, v in L.items():
        for s in v.split():
            if s not in seen: seen.add(s); jobs.append((g, s))
    for k in ("price", "worth"): os.makedirs(os.path.join(out, k), exist_ok=True)
    def one(a):
        g, s = a; o = [g, s]
        for k, t in (("worth", f"X{s}X"), ("price", s)):
            f = os.path.join(out, k, t + ".csv")
            if os.path.exists(f): o.append("kept"); continue
            r = "?"
            for z in range(3):
                try: r = yf.daily(t, os.path.join(out, k)); r = r and (r["first"], r["rows"], r["name"]); break
                except Exception as e: r = "ERR " + str(e)[:50]; time.sleep(2 * (z + 1))
            o.append(r)
            if k == "worth" and r is None: o.append(None); break              # no daily worth: the price is of no use here
        return o
    part, n = (int(x) for x in (sys.argv[2:4] or (0, 1)))
    with ThreadPoolExecutor(3) as ex:
        for g, s, w, p in ex.map(one, jobs[part::n]): res[s] = dict(group=g, worth=w, price=p)
    ok = [s for s, r in res.items() if r["worth"] and r["price"]]; print(f"{len(ok)} of {len(res)} funds with both series; no data: {' '.join(s for s in res if s not in ok)}")
    json.dump(res, open(os.path.join(out, f"fetched_{part}.json"), "w"), indent=1, default=str)

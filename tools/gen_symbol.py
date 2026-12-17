# -*- coding: utf-8 -*-
"""
PY32T020 QFN28 原理图库符号生成器
用法：
  1) 直接运行（用内置的手册数据，开箱即用）：
       python gen_symbol.py
  2) 把网页导出的「引脚功能表 CSV」丢进来（会覆盖内置数据）：
       python gen_symbol.py PY32T020_QFN28_引脚功能表.csv

产出：
  PY32T020_QFN28.kicad_sym        KiCad 符号库（v7/v8，可直接 Add Library）
  PY32T020_QFN28_pintable.tsv     Altium Pin Table（制表符分隔，可整表粘贴）
  PY32T020_QFN28_pinmap.md        引脚功能对照表（建库核对文档）
"""
import sys, csv, os, io

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ---- 内置数据（来源：PY32T020 数据手册 V1.2 表 3-2 / 3-3~3-5）----
# (脚号, 引脚名, 端口结构, 全部可选功能)
PIN_DATA = [
 (1,"VCC","S","VCC 电源 1.8~5.5V"),
 (2,"PF5","COM","TK_CMOD 触摸电容脚(必接电容) / TK_IN25"),
 (3,"VSS","G","VSS 地"),
 (4,"PF0","COM","TIM14_CH1 / OSCIN(OSCI) / TK_IN24"),
 (5,"PF1","COM","TIM14_CH1 / OSCOUT(OSCO) / TK_IN23"),
 (6,"PF2","NRST/COM_F","NRST 复位(option可改GPIO) / I2C_SCL / TIM14_CH1 / MCO / TK_IN22"),
 (7,"PF3","COM_F","UART1_TX / I2C_SCL / I2C_SDA / TIM1_ETR / TIM14_CH1 / TK_IN21 / SWCLK默认(option可改GPIO)"),
 (8,"PF4","COM_F","UART1_RX / I2C_SCL / I2C_SDA / TIM1_ETR / TIM14_CH1 / TK_IN20 / SWDIO默认(option可改GPIO)"),
 (9,"PA0","COM_C","SPI_NSS / CMP1_INM / ADC_IN0 / TK_IN19 / UART2_TX / TIM1_CH1N / TIM1_CH3 / CMP1_OUT"),
 (10,"PA1","COM_C","SPI_SCK / CMP1_INP / ADC_IN1 / TK_IN18 / UART2_RX / TIM1_CH2N / TIM1_CH4 / EVENTOUT / MCO"),
 (11,"PA2","COM_P","SPI_MOSI / CMP2_INM / ADC_IN2 / TK_IN17 / UART3_TX / TIM14_CH1"),
 (12,"PA3","COM","SPI_MISO / CMP2_INP / UART3_RX / ADC_IN3 / TIM1_CH1 / TK_IN16 / EVENTOUT"),
 (13,"PA4","COM","SPI_NSS / CMP2_INP / ADC_IN4 / TK_IN15 / UART2_TX / TIM1_CH3 / RTC_OUT"),
 (14,"PA5","COM_C","SPI_SCK / CMP2_INP / ADC_IN5 / TK_IN14 / UART2_RX / TIM1_CH2 / MCO"),
 (15,"PA6","COM_C","SPI_MISO / ADC_IN6 / TK_IN13 / UART1_TX / TIM1_BKIN / TIM1_CH1 / CMP1_OUT"),
 (16,"PA7","COM_C/COM_P","SPI_MOSI / ADC_IN7 / TK_IN12 / UART1_RX / TIM1_CH1N / RTC_OUT / CMP2_OUT / EVENTOUT"),
 (17,"PB0","COM","SPI_NSS / ADC_IN8 / TK_IN11 / UART2_TX / TIM1_CH2N / CMP1_OUT"),
 (18,"PB1","COM","UART2_RX / CMP1_INM / ADC_IN9 / TK_IN10 / TIM1_CH3N / EVENTOUT"),
 (19,"PB2","COM_C","SPI_MISO / CMP1_INP / TK_IN9 / UART3_RX / TIM14_CH1"),
 (20,"PA8","COM_C/COM_F","SPI_MOSI / TK_IN8 / UART3_TX / I2C_SDA / TIM1_CH1 / MCO"),
 (21,"PA9","COM","UART2_TX / TK_IN7 / TIM1_ETR / TIM1_BKIN / TIM14_CH1 / EVENTOUT"),
 (22,"PA10","COM","UART2_RX / TIM1_CH3 / TK_IN6 / TIM14_CH1"),
 (23,"PA11","COM_F/COM_L","SPI_SCK / TK_IN5 / UART1_TX / I2C_SCL / TIM1_CH4"),
 (24,"PA12","COM_L","SPI_MOSI / TK_IN4 / UART1_RX / TIM1_ETR / TIM14_CH1 / EVENTOUT"),
 (25,"PA13","COM_L","SWDIO(option可改GPIO) / TK_IN3 / UART2_TX / TIM1_CH3N / MCO"),
 (26,"PA14","COM_L","UART3_TX / TK_IN2 / TIM1_CH2N / SWCLK(option可改GPIO)"),
 (27,"PA15","COM_L","SPI_NSS / TK_IN1 / UART3_RX / TIM1_CH1N / TIM1_CH4"),
 (28,"PB3","COM_C","SPI_SCK / CMP2_INM / TK_IN0 / UART2_RX / TIM1_CH2"),
]

def load_csv(path):
    """读取网页导出的「引脚功能表 CSV」：脚号,引脚,端口结构,全部可选功能"""
    rows=[]
    with io.open(path,"r",encoding="utf-8-sig",newline="") as f:
        rd=csv.reader(f)
        header=next(rd,None)
        if not header or "脚号" not in header[0]:
            raise ValueError("这不是「引脚功能表 CSV」，请用页面里的『导出引脚表 CSV』按钮生成的文件")
        for r in rd:
            if len(r)<4: continue
            try: n=int(r[0].strip())
            except: continue
            funcs=r[3].strip().replace(" / "," / ")
            rows.append((n,r[1].strip(),r[2].strip(),funcs))
    rows.sort(key=lambda x:x[0])
    return rows

def elec_type(name, port):
    if name in ("VCC","VSS"): return "power_in"
    if "NRST" in name: return "input"
    return "bidirectional"

def kicad_sym(rows, path):
    L=[]; a=L.append
    a('(kicad_symbol_lib')
    a('  (version 20231120)')
    a('  (generator "gen_symbol.py")')
    a('  (symbol "PY32T020_QFN28"')
    a('    (pin_names (offset 1.016))')
    a('    (in_bom yes)')
    a('    (on_board yes)')
    a('    (property "Reference" "U" (at 0 21.59 0) (effects (font (size 1.27 1.27))))')
    a('    (property "Value" "PY32T020_QFN28" (at 0 19.05 0) (effects (font (size 1.27 1.27))))')
    a('    (property "Footprint" "Package_DFN_QFN:QFN-28-1EP_4x4mm_P0.4mm_EP2.7x2.7mm" (at 0 -21.59 0) (effects (font (size 1.27 1.27)) hide))')
    a('    (symbol "PY32T020_QFN28_0_1"')
    a('      (rectangle (start -15.24 17.78) (end 15.24 -17.78) (stroke (width 0.254) (type default)) (fill (type background)))')
    a('    )')
    a('    (symbol "PY32T020_QFN28_1_1"')
    half=len(rows)//2
    for i,(n,name,port,funcs) in enumerate(rows):
        left = i<half
        x = -20.32 if left else 20.32
        y = 16.51 - (i if left else i-half)*2.54
        ang = 0 if left else 180
        a('      (pin %s line (at %.2f %.2f %d) (length 5.08)'%(elec_type(name,port),x,y,ang))
        a('        (name "%s" (effects (font (size 1.27 1.27))))'%name)
        a('        (number "%d" (effects (font (size 1.27 1.27))))'%n)
        a('      )')
    a('    )')
    a('  )')
    a(')')
    with io.open(path,"w",encoding="utf-8") as f: f.write("\n".join(L)+"\n")

def altium_pintable(rows, path):
    with io.open(path,"w",encoding="utf-8-sig",newline="") as f:
        w=csv.writer(f,delimiter="\t")
        w.writerow(["Name","Number","Type","Description"])
        for n,name,port,funcs in rows:
            w.writerow([name,n,elec_type(name,port),funcs])

def pinmap_md(rows, path):
    L=["# PY32T020 QFN28 引脚功能对照表","","> 数据来源：PY32T020 数据手册 V1.2 表 3-2 / 3-3~3-5。建库核对用。","",
       "| 脚号 | 引脚 | 端口结构 | 全部可选功能 |","|---|---|---|---|"]
    for n,name,port,funcs in rows:
        L.append("| %d | %s | %s | %s |"%(n,name,port,funcs.replace("|","/")))
    L+=["","## 建库注意","",
        "- TK 触摸与 GPIO 数字功能不能同时打开（手册注 8）。",
        "- PF5 为触摸电容脚 TK_CMOD，必须外接电容。",
        "- PF3/PF4 默认 SWD、PF2 默认 NRST，可经 option byte 改 GPIO。",
        "- 工作电压 1.8~5.5V，可直接 5V 供电。"]
    with io.open(path,"w",encoding="utf-8") as f: f.write("\n".join(L)+"\n")

def main():
    rows=PIN_DATA
    if len(sys.argv)>1:
        try:
            rows=load_csv(sys.argv[1]); print("[OK] 已从 CSV 读取 %d 个引脚"%len(rows))
        except Exception as e:
            print("[WARN] CSV 读取失败(%s)，改用内置数据"%e)
    out=os.path.dirname(os.path.abspath(sys.argv[0]))
    k=os.path.join(out,"PY32T020_QFN28.kicad_sym")
    t=os.path.join(out,"PY32T020_QFN28_pintable.tsv")
    m=os.path.join(out,"PY32T020_QFN28_pinmap.md")
    kicad_sym(rows,k); altium_pintable(rows,t); pinmap_md(rows,m)
    print("[OK] KiCad 符号 : %s"%k)
    print("[OK] Altium 引脚表: %s"%t)
    print("[OK] 核对文档    : %s"%m)
    print("[OK] 共 %d 个引脚，30 秒建库完成。"%len(rows))

if __name__=="__main__":
    main()

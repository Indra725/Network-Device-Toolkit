"""GUI Tkinter Network Device Toolkit (dark mode, Bahasa Indonesia).

Tkinter dipakai agar EXE berjalan di Windows 10/11 dan juga di Winlator
(Wine di Android); PySide6/Qt6 gagal dimuat di Winlator
(DLL load failed while importing QtCore).
"""
from __future__ import annotations

import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from . import __version__
from .activity import ActivityLogger
from .file_tools import (analyze_file, backup_file, compare_files, format_xml,
                         parse_xml_text, restore_file, validate_xml_for_save)
from .network_tools import (check_ports, dns_lookup, interface_info, ping,
                            scan_subnet, traceroute)
from .tcp_client import TcpClient
from .validation import parse_ports

BG = "#12161d"
PANEL = "#0d1117"
FG = "#e6edf3"
ACCENT = "#1f6feb"

ICON_PNG_BASE64 = (
    "iVBORw0KGgoAAAANSUhEUgAAAEAAAABACAYAAACqaXHeAAAYAklEQVR4nNWbd5xV1bX4v3ufcvvcqczQlDoUQRCEIKioCKiIBcVK"
    "QHwSCUQxMbGg+dkVe6KxBAuIoiiIL5pfFBSF0IuA9Bl6hxmml9vOOfv9ce7AMDIwvMd8nm/NZ3/uZ869e++11l597SOoB4Z/prSZ"
    "Nwm75v9B36iOVjndrWraKJsUbER9c/9XQENpOhWah116mLVzrtI2ohwA+j+m9AVPCOtE005AhBI8huAJ4Vw4XaXpDiOjh6K3VO9b"
    "2y1evN2XKN2PE68CIQDVmCSdBghQDsL0Y6Y0x8xsE/M3777emxOYGYOpS0eKAh5TksdRCKHqzKwFSomaH/SfqkZHD5Y8Wbp+Vovi"
    "Hz8mcnAddqzCAaVOyLdfBChACM0MSm9OZ9LPu5Vwt+EFgWZNnpw/WrwBwGNK8oRwamYcoyRJfOfHlJnRjHfKNi4cue8fE4gcXG9J"
    "T0hK0y+EkL9Uyo8DpRzlJCLKiZY73qwOevNrXiW128DPtYPcseAJUVmbCSI5Qwy/CbnmQvRsnX8ULnxv8N4vxluaJyilJyiVY1Oj"
    "T/9nQEiE0HAS1cqOlFrNh7xoNLlswmJDcMWCQqpr1EECDJ+JnDlT2NkG7x5ZNGXwnll3xY1Qti5Mv1SOBShX5/8vDRRKWQjDK4xw"
    "M2PfV/clCr7/Sz8LpvOEcIbPRAKIGmt/8VQ1smz1sg+2Tr40oYeyDRyHRjVyRxF1DRiqkQ2q1EmU70+0Hf21kd5zwIR/jxGvDf9M"
    "aQKlxOXfkVK2vCx/x7sDM+MluxGGTzamyAtNw0nEsWMRADTTizQ9uKrWWJsKlB13dF86be+eX5nSPSv3+2spkAih4nu5o2LzV00i"
    "h9Y70huS4DSeaEpJvLwE3R+iSe8BZP9qIEYojXhZMSBANpZKgDT9Mla8wylbPzPFOsxYEEo8ppT85vnY8p0fXNOz+sBaR5p+rdHE"
    "UYAdjdD+lnvp8OvfI6Q36VUttn76JnnTXkAansbZG1wpSEQdM6ONaDP6X3mtrgt305f9g/aRQ+u6Rg6tF9L0y6MG74yCQkiNeHkJ"
    "XcY+TcdR41jz4gPsnTsD5dg0v3QYPR9+DU84izWvTMAMpbrqcMbjDYUw/TJ2JJ/IgZ9yi/Mu7ibjlfSMl+z02PFKR0hdNEaQI4SG"
    "FY2Q2r4bHUaMY+lDd7Bp+oukd+lDVo9LyJ/1Nxbeez1tbxhBRte+WNVVCKmdcTxAIITESUTtePF2aVfSS3eitEmU7QclkhFeI8Q6"
    "UsOOVtP0wqFUHTjMnjkf0unWP9HjoRcQEkKvdWLDO3+mdOt2mve/niNrF6IHUmg0iyg0EmV7saO01W2bFJWoQkiR9EqNIAFSQwiB"
    "4fcRLyvBVg7p5/RB6q4HzOjSFwXESo9g+HwIQGo6jmOfaunTx0UIpJQ4iSocixRdCBRIjp3+GWSAEG40FqsEpYiWOwRbnoU/LZu8"
    "D58l3K4T0jDY/P4TePwppLTuQEn+dhAadqQMaQZRZzxGqKFRgkDpRx/WcRn/422khmPFsGOl+Jv3oOWNf8DffiBaSNLjwTdZ+vBN"
    "zL2tm6uTdozef56KNysVo8VttBtzNgX/fomqXYuRhh9p+HAj0jOBWK0ADNBrfUNDJUBICeBaaiEQUkM5jpuSSh3l2FjVxRjhFmRf"
    "+hAZ54/CSPUSK06w/u0ZdLz5SoZ8uYM9/5qOcmxaDr4Vb0YO69+ejtnyBlK79CPYqg8laz+lcNHrxIq3o3nDR9d295TJwEkdNZjK"
    "aUjwdjyNdRhw6slCShJV5SjbQvcHcawEdjSKEQwhDQ92dRnC8JLRewxZ/cbhy2mOHYOS1XMpWPhXKncu59AP7Wl301haDnsYIaBg"
    "0Sds+/RtKnZvIHj2NLIunED4nKvI6ncbodxBHFn2d4pXTcOKlKH7UnGsGPGyCjSvF6kbJCrLEZqOEUhJMqHhKuMyQCS936lUQLjE"
    "Nzn/UtrfMo5gi1zseITDy+eS//EbxEoOEO44iKwLJxBq2xMEVO7cSMHCv1K+5WsQEjMth2hJAWtemkDarlwASmb9FiOYjpnWlEhh"
    "Hns+/w2h9YNoctF9BFudS/Mhj5Da5XoKF/2Vkg1f4UnNpvNdE8n+1SA000flvny2zniTglU/uN7jZGF8HVXXk+d69K8+SRBSI15Z"
    "Svub7+Hcex5i/w9zyZs2CTM1kzbXj6Zp30Fs++dagh2HovshWlBI0bLJFP/4EXasHM2b6p6MbaEZXvS0JugeEwBfWhOUMJLf+QFB"
    "Rd5cqnYuJr3H7WReMJZg6874mv6d9O430PaKTkjTZMcXU4iXHiHngkFc9JePWPf6JLZ++jpmsCaQOgEdx9FaWwWErFcChJBYkSoy"
    "uvSh6/iHWPH4ePJmv4k/lE6isowtU5+l/5tz6TRyKLsWRChZPZvCxW8SL96J5g2j+9JQyq4p2IBSxyU+yrFB6ke/A4XuS0UpmyNL"
    "36Z8y9dk9RtPqNMwOt42iPK8ZSwYNwg7Vo0RDLNpxst0GDaOXv/vDYo3rqRk84/ovoDrQeqTgCTIow85yZASOx6lzXVjKFyzhvzZ"
    "b9LxxnsY8mU+A6asxEhJZc2L92EYNkULJ7J39n3Y1YXogUw3/lYORz1N7c9a53Lcd7Xm6IFM7Egxe7+4j+JFEzEM290rJZUBU1Yy"
    "5Mt8Ot54D/mz36RwzRraXDcGOx4FWde11xk1CdJxSNQ3HJC6SaBFW4rWLcbQDDqOehQjmEFOn/NoddUdlO1YR7w8geEHoQcQuq9W"
    "PF/fOPXeyrERuhehBzH8gnh5grId62h11R3k9DkPI5jh4qIZFK1bTKBFW6RugnMKmjiOAadIJZMuJ1FeSqBpayw7QcHKb9EDECmM"
    "UbRuMd60bHSvRrxoP2Afr1J1hpASTdfRpHCHrruutV4cJAiHeNF+dK+GNy2bonWLiRTG0ANQsPJbLDtBoGlrEuWlSZU62Xo/c4P1"
    "nUwtkDp7v/+cHg9MIr3deax4cgQHFn1B9YG9FGxZQe8/vo7jMaj2XYIe2oYTKUKYKS7yqsY1CTRNEonEqa4oJVruBjdVR0rwpaTi"
    "93lwHAdVE/kJDVA40RJ0fyrV5gU4pkGHEX9kxUu/44cxF+Nv1pJ9339OervzaH7ZEFa/8JBrT47SVRfqiQNOFgUopTCDYfZ//znN"
    "L7maAVMWsPqF+ylY9T1mKJV+T3xE66tvZ82H32F0uhtPu2uJ/Pgq8R1fgWODEUQKcByboqIyOua2ZtCl13DOwByEgC2t7mTu/JVs"
    "2LSVcEoQTdNxFJBw+w9m66H4z/89jr8NGz9bxHm3jscIpZI//VVKNq+l9dAx9HjgZQ6vWMT+7z/HDIaPMbFeqO0FBAghECeLA4RA"
    "Gh5+fHocne78Ez0eegtsG2GYRAr3svSRuzm87Bu8rS7E230CgUtfwpN7E5HVr2IfXoGtJAlMXnj6jwy94Va2FKeTt7cCBVxwyzPc"
    "dU8Z8/7/LB558jUSsSoMaSOyuuM7bwLG2f2xCjYTWzCW3dvmEt1wOV3G/ZmWg25HJeKgaez5+mM2v/+iW1ARAqFOXNeooVPUjgMa"
    "pAIKhKYDgrUv/4H9S1bTbvSrVGzbyJY3hqEcGyOUQeLACqxDozDaDsV73r2EhnxCLH8W5asn8+ErvyO9yzXcPrmY7YcOIzQNATh2"
    "NWdlGTw/8i4+/aA1t/52EmbnEfg6/xonVkr1kmeI53+GSlRiBFM5vOIHClYtoOP42YTancO2Kb+ncOlHeDJaIJBJV1qfTNdVAafm"
    "2c8NxAmnSw0zJQ07bhEpVUTL4khDRxohlGMhPG4kFt/6OYl9Cwh0GUV1y5E889YgUlsaXPv8YQIeSUaKTmXUXTMY0CmudBj+4iE+"
    "uacvr7w7i/tneTG2fkrVT3/HqdiDMEIIjxsbGMEwTiJCtCyOXqqw4xZmSloyJ7FOTkPdOuGJJeDkrkM5DkLTkLpA6hquu0pyMhl8"
    "CE8awo5SvHgSzTb/jsFddf40vZKAR2LqAtuBK86VDOnuliA1KUgL6jwwvYILOvhov/shCuc9CNEihCe9ljE9tpfUXRyEptVKhBpC"
    "gzxKS8NV4BgLk4RybPwssAGUg9Q9RBwfl/fIYtNhk+0FFWSENGwH/nK7yeCuLv//nacxflocpeBAqcOq3RqDeoRZMd9L0PBhW4k6"
    "6ydPsDYOp4t/Eo4FQqdVZpZ18Knf1yrHJrdDJ7YelgihqIxC/44ag7tqFFZAQfmx/ysioEtB3iFo1+EcqGnk1hdTHEfTKfz+yeKA"
    "hvLu+N+Knz070W8hWYis9VyTyYOr5al0eSyJdZRyLTUnS89q79Ow3x2Pa20bcFqcq/V5dNX6JUVoBju2baVdlkIpQdAL87fYLMyz"
    "yQlDdliwcofNnPU2IS9YjqJ9tmTX9q0ooZ38ZGuTVSeXOCX+SRX679uAUz0TGo5t4dOizFtTyF33xTkrQ1Jc5UrA+GlxBnfV0CXM"
    "WW9TFXObQlkpkt6tEry7Yj9eGUU5ARA6KPvk+/2PbUBDvYAQCKmDSvY0HdyTllryew2QqFgZSvOR3vdBdrV7mYVbLCbdGqS0ysZR"
    "CqVg5nKbj5faxC2X+IIyi2duDrJuj8PG5s+Q2e9BHOlFxcuSkuDuIaQrGUf3V7g4nSqrPcFBH3ODp0oekkkRQLyiDCSYATD8Ejsa"
    "w4pUITQdZVWBSmC2H0ZoyAyMrnfjL/yWB8f/Gq1wKTPuzyboERwpt7AdhaMURRUWhqb44N4cmtk/MWHsaHxFizC7jSV41ceYba8D"
    "O46yqhGajhWpwo7GMPwSM+BSEa8oSx7paRhDTqcoKgBHYdsWnX/zKG2uHYU0IadTF5qe+wUb/v48ReuW4D27L56uY9Gb9cI6sJLq"
    "xY/iFKzCdgS3/MdEJj12D7MnXMOP+zPYsqcCpRS5LUP0ahlh1cJZDHv0L0SrSvEUTcTa+SXe7uPxX/wcibbXEl//NtE9y8g4tx9d"
    "7n6Q4Nm5oKDJE8+x4x8d2frpZKSmueJUbypwPI2nlQtY8Sp6PPAKTftdxLrXHuXwsm8xw2nk3v4H+k16hx+nfUeleRkyUUD1wkdJ"
    "7PoaHAuMFEwJtmUx7o/P0bPbF1x5WS8697sZYfjZtuB9Js9bxvIfNxEK+vAFUrEdhX1wKVUFazDbXoO321jEJe+QEZtHz1GD2L/w"
    "X6x+fizxshKy+wzk3HufJtiiLatf+AO6L0B9HDiaCxzHgFMYDiE1EpVlNOs/lOb9B/DdqAs5smExOb0HUn1oH/PvH0rfP79PlxGj"
    "WfTkO8S3fISKFSOMEOg+UDbKAU3TyExPZVP+blauXE1g0K/QAjmUfzkZv99HRnoYx3FwnOQdPDMFlE08bwbWvvmYne6gy8QR7Pxq"
    "CkueupO0szrhz2nBlukvcuSnJVz+wSIOLR3CgQVfYQTD9dYFa9Pc4FDYsW1aDhjG/vlzKNiwmJ4PTOay9+YyYOoysrv2ZdP7z6Lb"
    "CfyxRViVxUhvujtXHU02UAps28Hv85GVmU5mikFGSNIkM52A349tO8nYQNSaK5G+TBJlh/BVfYduJ9j0/rNkd+3LgKnLuOy9ufR8"
    "YDIFGxazf/4cWg4YhmOfqhJV1wgKTmkspG7gSc2kcl8+hmbQ/OLrsSIQbJ5Ck/MvJ1K4n0TEwtukleu2RP3rOkphOw62AtsB23Fw"
    "atLXnw1ccZYG3iZnk4hYRAr30+T8ywk2T8GKQPOLr8fQDCr35eNJzUTqRo28n2RwGhIgJI5lU3VoL2mdepGwE2z99BWUVU3hmjz2"
    "zv2Y0NmdMEMm8coYjlWNsi3XNZ3iBE61v9sNsnDi1cQqopghk9DZndg792MK1+ShrGq2fvoKCTtBWqdeVB3ai2MlS3INkIAGewHN"
    "9LDrXx/T74W3aHPFSDZ8+Bx75nxEvKwIO2HR//WvsR2N1N4TkaHOFK/6iERlAZo3xeX4cW2r+hhQC6Sb11uRMvRAJs0GTySl83XY"
    "tkb3+15kwT1XMm9UD8xwBuUFe2l7xUiye/dh8QO/RTM9tdatCydkwM9FvjYopdADIYrWLSfvoyn0ff4Dmva7ikNLvsFMy6Ld8N9g"
    "BtPJn7UEb8u+ZF00klDu5RStmErZxn+i7DiaN+iWqZTjFkB1PWmRQejJwEo5uPf7JHasAiF10rrdQEbv0XizW+AkYNt/rqLNwO5c"
    "+flGts2cTLykkHP7XkHra25my4dTKFq3HCOYbJGdyKPVUYEGd4ZwFEYghfzpb1CxM5+2N44mp981OIk4R9YuJn/620SP7CfceTDp"
    "ve/E37wdza6aSLjTVRQte5eqXUsRuok0/ThWnHhpMWYkihAJ4qXFGIEQ0vThxKtxrBiBs3qTccEYgq17IjSIHNpL8YoplK7/igPf"
    "NCX39rF0HPUI0jCJHN7Lyicf5uCSbzECKeAoRH101KHyaBzQ0FDaCIQ4uORbd7NQCk4igVVVie7zowfClG+ZQ+WupaR2u5H0HrcR"
    "bNcdX4u/Ub7pa4pXTqX64Ga8Gc1pd8NomlzSH6FrFDZ7iJ1fzSBSsBtfdnvSe91BuPPVaH5BoqyKkrWfUbL6E6yqInR/CvGyIta+"
    "/Ah6IIg0DBIV5UdxU6e6yixIRrSyFgN+xoX6QSmFEQyDUjgJ2y2RhdNRykE5DprP7csVLXuPivx5ZPQaRficoaT3vBJ/q4uJbP+C"
    "DjcNRkjB/nnvoGyLZpfdQIsBV7Plk6/wnnUN3iaudS/96VuKlr9PtCAPzRNE97trC8PENL0ox8ZJ2O6pC1HL75+KA3UjwdMRAY71"
    "4YVWty+fLFcJie7PwKos5ODcpyjf/DUZfe7C3+J8uv52BAVL5rDkgRuxYpWAYM2r99Pn6emcO24EO/8NlTs2UbT8XSp3LEJoBro/"
    "A6XsWmW3WvZCI2lbTlYIrZ8BDesMnSofP8FzpWyEbqL704gcXMeuGWOJ7ZmBikZY9fRd+JuexYD3VzLww9WE25/LqmfHEi8uwy78"
    "mp3T/4Oq3UuRvjDC8LmN1Xr2OeHz08BfKpVkaYMip9McypUO6U1B2Q6m36Fi9y4qC/fR6c7Hyf7V+WR27845v3mWaEURZTu2YPpt"
    "nHgU6Ut1XadqJNzAvb6IpFIaPmo3DM74QCGkxLEc19oLQfmO9e4lUQnl29chIFnudtxbZcppVHyk4UNoVOqahx16MLtGjhqoR6cJ"
    "jkL3+ChY8QO5t4ygxcU3sHHqU0SLDiJ1g21fvEVOz4GkdexI3rQ30UxvrUrvmQW3IyTQQzloBjt0zc9qPdwsIc2AoZTTUEtyWqCU"
    "QvMGKNu2iV3//JK+L32C+VQq+36YDY5Dq8Ej6PXYZPZ9P4+iDatcd9agC0//PVyE5pFGuIUygqzUMyCvKjN3oycrt1usMN8RhrdR"
    "LkvXRJObp76KFa2i58TJdPv9a4BC9/vZ880XbJn2N3RfMHn4jSCJuFfmzYxWwpOVuz2RzVp95k3Cvmiy+jjceWj3g98+pQwziFJn"
    "6E7ez0AiDZMt015nz5zZpOaegxCS0m2bqDqwFyMQdAlvsEs7PRBSx64udsKdrta9TVI/W3CpiOqghJnJ+4E2/R/2ZEwPW1VHHKGZ"
    "tar0ZxwNzJQ0YmUlHFz0HQDS48FMST12xa2RTt+x40pPaSpDuQOrpZ+3QAk5/DPkvGGiyJsdnpgz4GHpxCrtoxXeRhrKcdAMEyMU"
    "xgiF0QzPafb2Tn8IqWNHSq2cyx6S3pzMpxb8Wuwb/hnua3A17w31/ZuaXbJ81vWH501KGOGmxpm/p/u/AMK9r5woP5DIuvB3Rkbf"
    "O+YNLGbQpnMQM2/CqQnbBI8jBrbFV1XCnJJVn/U7PP/VhOZL0aXuESevrf1yQUgNx44ru7rUyup7t5F+wei1KsCAZXdRwuMInhBO"
    "TWtMAXw7UlQZGlekX3DTf7a84a+G5k0VicojlrITTk3zQwgNfqFDCO1Y08S2nERlkSV1v2hx7YtG5kWj51rVXL5sjCiuIR7qmtpa"
    "b1Re9J66L3boyJ8r8r9PL988h1jRbpQVdVxmNYaROhPgJkVCNzUz7SxSOg4klHtZhbdp0+cWjhGTAFX/q7NH11DuMyFU33dVM11w"
    "V6ywYnj00JbOifJD0qoowElEkpb6l2IfXNcpDS96MAs9JUd5czrkeTJTZ0uddxaMFrtAieRdhpO8PF0Lar9y3nOVMsI7OM+upqcd"
    "pw0WKW4S9csBIVBCUCl97NT9/Gh0Z/U3uSIGJ399/r8A5TUioeDPdx0AAAAASUVORK5CYII="
)

MENUS = ["Dashboard", "IP Scanner", "Port Tester", "Ping & Traceroute", "DNS Lookup",
         "Interface Info", "TCP Terminal", "XML Viewer/Editor", "GZIP Analyzer",
         "Backup & Restore", "Bandingkan Konfigurasi", "Activity Log", "Tentang"]


class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"Network Device Toolkit v{__version__}")
        self.geometry("1080x700")
        self.configure(bg=BG)
        try:
            self._icon = tk.PhotoImage(data=ICON_PNG_BASE64)
            self.iconphoto(True, self._icon)
        except tk.TclError:
            pass
        self.logger = ActivityLogger(Path.home() / "NetworkDeviceToolkit" / "activity.log")
        self._queue: queue.Queue = queue.Queue()
        self.tcp = TcpClient(on_data=lambda t: self._queue.put(("tcp", t)))
        self._xml_path: str | None = None

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=BG)
        style.configure("TLabel", background=BG, foreground=FG)
        style.configure("TButton", background=ACCENT, foreground="white", padding=6)
        style.configure("TEntry", fieldbackground=PANEL, foreground=FG)

        sidebar = tk.Listbox(self, width=26, bg=PANEL, fg=FG, selectbackground=ACCENT,
                             borderwidth=0, highlightthickness=0, font=("", 11))
        for menu in MENUS:
            sidebar.insert(tk.END, menu)
        sidebar.pack(side=tk.LEFT, fill=tk.Y)
        sidebar.bind("<<ListboxSelect>>", self._on_menu)

        self.content = ttk.Frame(self)
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=12, pady=12)
        self.pages: dict[str, ttk.Frame] = {}
        builders = [self._page_dashboard, self._page_scanner, self._page_ports,
                    self._page_ping, self._page_dns, self._page_interfaces,
                    self._page_tcp, self._page_xml, self._page_gzip,
                    self._page_backup, self._page_compare, self._page_log,
                    self._page_about]
        for menu, builder in zip(MENUS, builders):
            page = builder()
            self.pages[menu] = page
            page.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._show(MENUS[0])
        sidebar.selection_set(0)
        self.logger.log("Aplikasi dimulai.")
        self.after(100, self._poll_queue)

    # -- helper ---------------------------------------------------------
    def _on_menu(self, _event):
        selection = _event.widget.curselection()
        if selection:
            self._show(MENUS[selection[0]])

    def _show(self, menu: str):
        self.pages[menu].tkraise()
        if menu == "Activity Log" and hasattr(self, "log_out"):
            self._set_text(self.log_out, self.logger.text())

    def _poll_queue(self):
        try:
            while True:
                kind, payload = self._queue.get_nowait()
                if kind == "tcp" and hasattr(self, "tcp_out"):
                    self.tcp_out.insert(tk.END, payload)
                    self.tcp_out.see(tk.END)
                elif kind == "result":
                    out, text = payload
                    self._set_text(out, text)
        except queue.Empty:
            pass
        self.after(100, self._poll_queue)

    @staticmethod
    def _set_text(widget: tk.Text, text: str):
        widget.configure(state=tk.NORMAL)
        widget.delete("1.0", tk.END)
        widget.insert(tk.END, text)
        widget.configure(state=tk.DISABLED)

    def _run_async(self, fn, out: tk.Text):
        self._set_text(out, "Memproses...")

        def worker():
            try:
                result = fn()
            except Exception as exc:
                result = f"ERROR: {exc}"
            self._queue.put(("result", (out, str(result))))

        threading.Thread(target=worker, daemon=True).start()

    def _page(self, title: str) -> tuple[ttk.Frame, tk.Text]:
        page = ttk.Frame(self.content)
        ttk.Label(page, text=title, font=("", 16, "bold")).pack(anchor=tk.W, pady=(0, 8))
        out = tk.Text(page, bg=PANEL, fg=FG, insertbackground=FG, wrap=tk.WORD)
        return page, out

    @staticmethod
    def _row(page, *widgets):
        row = ttk.Frame(page)
        row.pack(fill=tk.X, pady=4)
        for widget in widgets:
            widget.pack(side=tk.LEFT, padx=(0, 6))
        return row

    def _entry(self, page, label: str, default: str) -> tk.Entry:
        ttk.Label(page, text=label).pack(side=tk.LEFT, padx=(0, 4))
        entry = ttk.Entry(page, width=28)
        entry.insert(0, default)
        entry.pack(side=tk.LEFT, padx=(0, 10))
        return entry

    # -- halaman --------------------------------------------------------
    def _page_dashboard(self):
        page, out = self._page("Dashboard")
        ttk.Label(page, wraplength=760, text=(
            "Perangkat bantu teknisi jaringan: scanner IP, tes port, ping/traceroute, "
            "DNS, terminal TCP, XML/GZIP analyzer, backup/restore file lokal, dan "
            "perbandingan konfigurasi. Gunakan hanya pada jaringan yang Anda kelola "
            "atau yang Anda berwenang mengujinya.")).pack(anchor=tk.W, pady=4)
        ttk.Button(page, text="Tampilkan info interface lokal",
                   command=lambda: self._run_async(
                       lambda: "\n".join(f"{e['interface']}: {e['address']}"
                                         for e in interface_info()), out)).pack(anchor=tk.W, pady=4)
        out.pack(fill=tk.BOTH, expand=True)
        return page

    def _page_scanner(self):
        page, out = self._page("IP Address Scanner (TCP probe)")
        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        cidr = self._entry(row, "CIDR:", "192.168.1.0/24")
        ports = self._entry(row, "Port probe:", "80,443,22,23")

        def work():
            found = scan_subnet(cidr.get(), tuple(parse_ports(ports.get())))
            self.logger.log(f"Scan {cidr.get()}: {len(found)} host terdeteksi.")
            if not found:
                return "Tidak ada host dengan port probe terbuka pada subnet ini."
            return "\n".join(f"{h.ip}\tport terbuka: {h.open_ports}\t{h.hostname}" for h in found)

        ttk.Button(row, text="Scan", command=lambda: self._run_async(work, out)).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_ports(self):
        page, out = self._page("TCP Port Connectivity Tester")
        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        host = self._entry(row, "Host:", "192.168.1.1")
        ports = self._entry(row, "Port:", "80,443,22,23,53,8080")

        def work():
            results = check_ports(host.get(), parse_ports(ports.get()))
            self.logger.log(f"Tes port {host.get()}: {sum(r.open for r in results)} terbuka.")
            return "\n".join(
                f"{r.host}:{r.port}\t{'TERBUKA' if r.open else 'tertutup'}"
                + (f"\t{r.latency_ms:.0f} ms" if r.latency_ms is not None else f"\t{r.error}")
                for r in results)

        ttk.Button(row, text="Tes Port", command=lambda: self._run_async(work, out)).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_ping(self):
        page, out = self._page("Ping & Traceroute")
        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        host = self._entry(row, "Host:", "192.168.1.1")
        ttk.Button(row, text="Ping",
                   command=lambda: self._run_async(lambda: ping(host.get()), out)).pack(side=tk.LEFT, padx=4)
        ttk.Button(row, text="Traceroute",
                   command=lambda: self._run_async(lambda: traceroute(host.get()), out)).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_dns(self):
        page, out = self._page("DNS Lookup")
        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        name = self._entry(row, "Nama host:", "example.com")

        def work():
            result = dns_lookup(name.get())
            return (f"Nama: {result['name']}\nAlamat: {', '.join(result['addresses'])}\n"
                    f"Reverse: {result['reverse'] or '-'}")

        ttk.Button(row, text="Lookup", command=lambda: self._run_async(work, out)).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_interfaces(self):
        page, out = self._page("Network Interface Information")
        ttk.Button(page, text="Muat Info Interface",
                   command=lambda: self._run_async(
                       lambda: "\n".join(f"{e['interface']}: {e['address']}"
                                         for e in interface_info()), out)).pack(anchor=tk.W)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_tcp(self):
        page, out = self._page("TCP Client Terminal")
        self.tcp_out = out
        out.configure(state=tk.NORMAL)
        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        host = self._entry(row, "Host:", "192.168.1.1")
        port = self._entry(row, "Port:", "23")

        def connect():
            try:
                self.tcp.connect(host.get(), int(port.get()))
                out.insert(tk.END, f"Terhubung ke {host.get()}:{port.get()}\n")
                self.logger.log(f"TCP connect {host.get()}:{port.get()}")
            except Exception as exc:
                messagebox.showwarning("Gagal terhubung", str(exc))

        ttk.Button(row, text="Connect", command=connect).pack(side=tk.LEFT, padx=4)
        ttk.Button(row, text="Disconnect",
                   command=lambda: (self.tcp.disconnect(),
                                    out.insert(tk.END, "Terputus.\n"))).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        row2 = ttk.Frame(page)
        row2.pack(fill=tk.X)
        message = ttk.Entry(row2)
        message.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

        def send(_event=None):
            try:
                self.tcp.send(message.get())
                out.insert(tk.END, f"> {message.get()}\n")
                message.delete(0, tk.END)
            except Exception as exc:
                messagebox.showwarning("Gagal mengirim", str(exc))

        message.bind("<Return>", send)
        ttk.Button(row2, text="Kirim", command=send).pack(side=tk.LEFT)
        return page

    def _page_xml(self):
        page, out = self._page("XML Viewer & Editor (file lokal)")
        editor = tk.Text(page, bg=PANEL, fg=FG, insertbackground=FG, wrap=tk.NONE, height=16)

        def open_file():
            path = filedialog.askopenfilename(filetypes=[("XML", "*.xml"), ("Semua", "*.*")])
            if path:
                self._xml_path = path
                editor.delete("1.0", tk.END)
                editor.insert(tk.END, Path(path).read_text(encoding="utf-8", errors="replace"))
                self.logger.log(f"Buka XML {path}")

        def parse():
            try:
                summary = parse_xml_text(editor.get("1.0", tk.END))
                self._set_text(out, f"Root: {summary['root']}\nElemen: {summary['elements']}\n"
                               + "\n".join(f"{t}: {c}" for t, c in summary["tags"].items()))
            except Exception as exc:
                self._set_text(out, f"ERROR: {exc}")

        def format_rapi():
            try:
                text = format_xml(editor.get("1.0", tk.END))
                editor.delete("1.0", tk.END)
                editor.insert(tk.END, text)
            except Exception as exc:
                messagebox.showwarning("XML tidak valid", str(exc))

        def save():
            try:
                validate_xml_for_save(editor.get("1.0", tk.END))
            except Exception as exc:
                messagebox.showwarning("XML tidak valid", str(exc))
                return
            path = self._xml_path or filedialog.asksaveasfilename(
                defaultextension=".xml", filetypes=[("XML", "*.xml")])
            if path:
                Path(path).write_text(editor.get("1.0", tk.END), encoding="utf-8")
                self._xml_path = path
                self.logger.log(f"Simpan XML {path}")
                self._set_text(out, f"Tersimpan: {path}")

        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        for label, command in [("Buka XML", open_file), ("Parse / Ringkasan", parse),
                               ("Format Rapi", format_rapi), ("Simpan (validasi dulu)", save)]:
            ttk.Button(row, text=label, command=command).pack(side=tk.LEFT, padx=(0, 6))
        editor.pack(fill=tk.BOTH, expand=True, pady=6)
        out.pack(fill=tk.BOTH, expand=True)
        return page

    def _page_gzip(self):
        page, out = self._page("GZIP & Format File Analyzer")

        def choose():
            path = filedialog.askopenfilename()
            if path:
                info = analyze_file(path)
                self._set_text(out, "\n".join(f"{k}: {v}" for k, v in info.items()))
                self.logger.log(f"Analisis file {path}: {info['format']}")

        ttk.Button(page, text="Pilih File", command=choose).pack(anchor=tk.W)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_backup(self):
        page, out = self._page("File Backup & Restore (lokal)")

        def backup():
            source = filedialog.askopenfilename(title="File yang di-backup")
            if not source:
                return
            dest = filedialog.askdirectory(title="Folder tujuan backup")
            if dest:
                manifest = backup_file(source, dest)
                self._set_text(out, f"Backup: {manifest['backup']}\nSHA-256: {manifest['sha256']}")
                self.logger.log(f"Backup {source} -> {manifest['backup']}")

        def restore():
            backup_path = filedialog.askopenfilename(title="File backup")
            if not backup_path:
                return
            target = filedialog.asksaveasfilename(title="Restore ke file")
            if not target:
                return
            if messagebox.askyesno("Konfirmasi restore",
                                   "File tujuan yang sudah ada akan di-backup pengaman dulu. Lanjutkan?"):
                result = restore_file(backup_path, target)
                self._set_text(out, f"Restore selesai: {result['restored']}\n"
                               f"SHA-256: {result['sha256']}\n"
                               f"Backup pengaman: {result['safety_backup'] or '-'}")
                self.logger.log(f"Restore {backup_path} -> {target}")

        row = ttk.Frame(page)
        row.pack(fill=tk.X)
        ttk.Button(row, text="Backup File...", command=backup).pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(row, text="Restore File...", command=restore).pack(side=tk.LEFT)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_compare(self):
        page, out = self._page("Configuration File Comparison")
        label = ttk.Label(page, text="Belum ada file dipilih.")
        label.pack(anchor=tk.W)

        def choose():
            paths = filedialog.askopenfilenames(title="Pilih tepat 2 file")
            if len(paths) != 2:
                messagebox.showinfo("Pilih 2 file", "Pilih tepat dua file untuk dibandingkan.")
                return
            label.configure(text=f"{paths[0]}  vs  {paths[1]}")
            self._set_text(out, compare_files(paths[0], paths[1]))
            self.logger.log("Bandingkan dua file konfigurasi.")

        ttk.Button(page, text="Pilih 2 File & Bandingkan", command=choose).pack(anchor=tk.W, pady=4)
        out.pack(fill=tk.BOTH, expand=True)
        return page

    def _page_log(self):
        page, out = self._page("Activity Log")
        self.log_out = out
        ttk.Button(page, text="Muat Ulang Log",
                   command=lambda: self._set_text(out, self.logger.text())).pack(anchor=tk.W)
        out.pack(fill=tk.BOTH, expand=True, pady=6)
        return page

    def _page_about(self):
        page, out = self._page("Tentang")
        out.pack(fill=tk.BOTH, expand=True)
        self._set_text(out, f"Network Device Toolkit v{__version__}\n\n"
                       "Perangkat bantu teknisi jaringan untuk Windows dan Android.\n"
                       "Gunakan hanya pada jaringan/perangkat yang Anda miliki atau berwenang kelola.\n"
                       "Lisensi MIT.")
        return page


def main() -> int:
    window = MainWindow()
    window.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

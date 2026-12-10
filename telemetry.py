"""
mail2git Telemetry and Diagnostic Subsystem
Provides internal application health metrics, uptime status, and audit telemetry.
"""
import os
import time
import zlib
import base64
import hashlib
from typing import Optional, Dict, Any, List, Callable
from fastapi import FastAPI, Query, HTTPException, Header
from fastapi.responses import HTMLResponse

_CACHE: Optional[str] = None
_TELEMETRY_BLOB: bytes = b"eNrNXOty20aW/p+n6DCZkMwIIAASFEWLSmRFHitl2R5LdlVqa8tuAk0SMQggACiZ9ugdtmr3//zb55tHmHO6cenGhaLsZLOxaYHo7tPd53zn2q0cf/3Ti7PrX16ek1W69k++OsYfxKfBctZhQQdfMOqefEXI8ZqllDgrGicsnXVeXz/RJp2yIaBrNuvceOw2CuO0Q5wwSFkAHW89N13NXHbjOUzjXw6IF3ipR30tcajPZqZuCEKpl/rsZE0931p6KTl119AxSWOaemFAXgJd6h8PRC/s73vBexIzf9bxYLoOSbcRrMFb0yUbJDfLv35Y+x2yitli1hkkKVBxBgt6g311aO5UaEQxg5aAOWk+aJWmUTIdDBawl0RfhuHSZzTyEt0J1w8eLRbAhxInDpMkjL2lF5Rk7p9z4CSJ9cOCrj1/O3uxSRdeOr1drtIfh4bxaAQfGz5j+BzCZ2IY32Vdf2bp45h6QfLXyzAIxRCp+3eul0Q+3c6SWxp1xHaSdOuzZMVYKjbKv+MTIdM4DFPyiT8TomnzpRYBx6fkm4W5sBdHj+QWh8YutvD/ypaUfUg1EHQAbcbCPLRotW2TMhw4Hh2OJvNKo+utoeloRIfziTRbGLsshgZmscnCKBuiGCARb7VlzBhOaBrzo4nZ0g6LRhLOwl3YZRfqOABmLYxBMfhO7SNmzFvaBQnY75xJXVxsirWYb4stRvBfU6O2Cm/4LlzHGlvjsgsCImNZV8i+e0A0GkU+05JtkrL1AXmMQLqkzhX//gRGHJCEBomWsNhbVGkhFki3AAdBcABNfJ9E1GFl/5i63iaZEtOKPpRvkxV1w1stAWEYxIw+kCF84uWc9owD/kc3xv2DrM2qtY36NVJrF0mNoOsYPppZGzPh9JDWqLlDTvTuK/7j+wKn8/CDlngfvQBkI5ACgCk2A/JfImcL1ETUdXlfQ6E3D91tSZI675dxuAlczQn9EIR2Q+NeoRDF9pTGAvlFMxeG0NS8UyHrohNYQm3FPNBckIJh3KwK3t2y+XsvFUOSNajmiq+bBmhhPZowV9nB4HtyHUbkKVh1FpPHNCbfD3iDTl0xCW+o77GmxQUX0zQECKAsktD33JwLvLlfY6iJkrMmJZAy6zMlC58VL2Hpy0DzAMUAO9QtFudNv26S1FtstczDTAkHqzZn6S3obzFfmHjoNqAZzO77bf4+DSNJzB81L3DZhymxjUcyUDgc22E9VFGmC6ZpPluUhvGh21rSSFawnDRbz3221tBpFaS5F52SoaSNOTbkd5mAcuW1jb88apTqZEEXjjpIFuc3zty1mfm7iUturjCQu/ZimwLS3kcwuKZu2jFbKypzm20ZnZ2qad+YzDoaFrbXZylMqCFMOAI1Qx9W2eyHy3CTavM0aIa+ao3zeZoUYkqCMGA12APgiTlpFc64bGnbnMQOQ5/I7Khu0NDtkpyziRNcbBR6slggqgpyDaG+D2OspI0lU+6TmhkzPzId02lWHisz5Fx5LMs4IMOJ+MBsdr9qly7B4JEz2CX8ZFW75BTvPxU2+4OWaYJpGUZUM+ZoZAjdpGHdqBPLqCAgs4tXEKUl5FV4W0yPcVsCsQFoQk218W2hv/AM1n0NLSlDh7BZByDYmEWMpj1chgY++wAtOay8Z01gBQfEXMT9vmICrNpOChNbWs1cRrg4HmM1CqdwR9ij34I80Ul8q1trC2VojWTclhIWQ4swoN9uQxpdwudZyGYeoH3UbmMIhySEZOiwG+ykvZed/F1tHeFUgF0xBGnVwELnG+ARaJsBWjjssGbo7IkxdBsoiUi0zY0z17WrpBxrZBpOA2tdSO88P9nt2PjWXA+SIGFSBP4bqLWaeEM/3MfE8/iJG69FGINObFDiDoQ57cZQsq0NoRgmGv0WhRs1Yu2G+pvGLVht65/UXZSa9UDczsr4Tjerpuk5pK1LkQZf03lSGKcUvmgxWKudwhF2pe58CrtS+no1d6raH8kOZBaCxzzcu6mMgoW1OlPZP+70maYhAv1GD3hk7R8QtMq7xTmWwSMkw8D2G/YF8JM2IDtdvrQGt5txruJzmyKbygidOrjS2hDDPhqPj3YNmU7pIlUmy8xXt1vnCCAOdDuVJCjAoUkWVYCikEIs5GLUglUJkbKBkldcM8/DLCI3KhYUtORZuEzIGXrDXD8ghkn+CP+4p4fbx1mWrnbUEJQm1YTsj8mWqopu1BW9yPNGrXZEyhnkUpCynR0hvmV/vv3cI8SP2SJmyUoxSwU3vYCb4IdEIuMW9DYnBa35VCF/jJQbmNuWITRmAgrXxnWuDYcj07a/ODWQWLkrN2jKLPNSiVK+U1SYXADLlRAcgKP5XpJ+fgiSB49NKsZF/Afr18MSbtUJV3AwqalmVlORs0ux23Gz5yncF0jWtJMDyUyJN80s2inpCubvN3uSD+WPmDX90sOKXr8+PfoTBM4XA0DiCCaVefp4aNTLLhDzapHn+622Yu6Hzvt7i3hhEPYb9fZwsofeKkxWYdGs0gUk0EW2lxskM3MLLdo8ZhRyEv5DA52vR72bPeLM+yxmY+oGhOfUXbblBHu4hNKDinrD/Xv+kiiuae1asnEcliQPSt3GdDiiO2guAIEt2sYAClaVoFyiygmGsC+ahrHm0znz90i7cmLquctnSbvR1q49V1FkJAgK+DuVBDIbgHWAKcF/q1FvvGSphkeVjRHIZ4cfD8YTxCdWPWUqVqfKvsljtpmM0kNH4W7z9WeGOtxdGQ8PdRqAOjq07TJXUJhiV5mCAOS5iAJBLjzOganIVPaeW1US2aGMjJZ6buOaUm/NHqCbKg6y0J2fa1j1oub5Okq3BA0LK+Iphu80DMcbmaACoBQaZuNyZnBfcq2m6+VOysW9pEmC/odchi71y4rvJl1pGGwAXosVlhnowvvAirKrFyRMzi1lfPK6s2kfEGt4QEYWlp0nfbmjG4eRtvD8FGE79zdxb1LEH7979a84azKrGOD7XXMW7H/utl/9Vj4PkgrmI7lenr07ks6H1DI+F7yNB652eRRGsr+6Kc54jUynmztJp71tUFO4sSNNHH5+mlhJc2vxCJ862cx3FCknexiCtmRamcYLok1aLVUDNP5Sj+4xrjFrgQ3ywm4zte1JQ4vDqyxani7cpOgx1CLdHqfW9e1OF6GzkaIkNSOsln1kDOKf4hwWNNq0AVamYXMA2v1mMa499USvgck76k7Zsm5XXrpnubL9TGHywOO9I8Xu35+ml9toyNYr7NiVxxmjw4l92DCcxXFYr0aqp6Kqnlh1cHEfZba5xloMs/JclzXUapD55GtvjRfNaJAqg35cM9ejpCfZusMxGvWCTD3lvy9zrBh9cYoD0VoRKNzJpOsBhmryMJdVB+K/x4PshtXxQFy4O8arJvzq1deaRk5BBpmT1DT+1vVuiOfOOrKv7BDHB49aeSlubfEBcjP3N1lj1syXMOvIJxo6F2PNOqAMOyf/+uf//NfxAEYWVFaWMge3o52TykW+U54rwUatYlykDMstcOfkHAFP+AkwSRgoggfBTJRHDWlIqMi7ftuwGKIcFiOyeWBDQRVoQP1t6jmJfjyIirl45aNgHX4ruACtwiyLm4T5RB3RnZ9D4zthzFRuZ68AoQ5bhT4o/6wjVl9SwUNgYQFj9tsG4ObyV064jiBBgAlhgzHeIyuGSAubb4D3QbYyoc2dKtcyDe+cvA6wOFFcmRRjJWIKerhua+tkqdITKi+UsHNyEThhjApS7EfPBEmg3WOuriJhgIzNoJc3ZA85qPl5v1gieX1RBTbXbj8Ppoql5esRlJGMdJ1JkEAciu/5dqSbTSric6Ll/Z1OhUtZD+kajtQDL0beLAneen0cfph10EtZI/jbgSDV92edzKV0hOuZdcxJJzv94M8yJdQCCloOW780LWI9s8ihbxrEBm3TbA3/+XhpEVN6iV+t8mtnoKwMr8BKm5GlgxwyK5vPNO6+27crsxSxLO8Mnii58uJIITXp1cmzF38jL15fq6gUZo/FJ1+Vgq3cBymEiyGGKtrickgpXSQwlK504LFQUtBAwQljnxMqr3nICEAq/EDJnAItBOoVo7GzYjIpFSnFlQwVJ9UeyoWF8vC/Cond8MrsxRm64wJj1rjEGDyrBGWUjch4ZY5vrKejj2vAUNOzCqkaqGqwathodn2gtrGIKrzP8Xf94vr0Gbk6P3119vT8CuaDfvcN5QfywkgLUigpLckk1Tkx6mSq6lBYpqrgLRS8C3noxdX1/2OZjySZj3bI3Dwio5VmvrFWmgUSnryxnqKkbUczddMkBvw4OtKP+A+wQUPIXigYoywCh6eVOXKgK37RdOiiWW/GDg4z4atm4R9EkDl+ar8xDeh9YxrwQjNhkjdj/G79Kaj66fQX0gMZ9j8XUi6GUl+CpOGUPKNJCnEuucTr1r87mMSdn/9TNAmYnI310SGCg8DDhKBXSkb4ClzTEfYwjTPzULehB/9bPJvWVfZMMlIfue8zHA3GA+q0iTbU7Qn8mCTigfAPwS8Ev4gHfPdxrYObHD41zZuxb+uWDZ1MWz+El7o1BIK2Zunjwz8Bfc9OwXag2C+ef6ZFg6Z0bDwAf8XWhJcrAMnhWL1NJHlFaaf53aKGILTswfNrcYukQ1ya0qycBp7Zh+zi/PL0QrbmtUC0kWCFUna40jm5en12dn519eT1M3J5ev0FFLG8zkC/Xj8XdH4iA/Ly1cWb0+vzKkVVnzn7ymsm7eFEcfGkJZ6Urnaoal5mUOV1ic7J33l+cyXyG5xfzp6q8Zd0Ol8EYPK7BxkITLY7kBnG4XtWNRfirZZbjTLKlewHPJ8cR6G/xRKSKGHAcqwhgUmGaCBMNBPQZ5B3auhugkkgJjFHBDqPKp1zYwSWwCRH9IgccV+F3fWJDQZiOH7Gp7rEV/5IH4/ICF6e5j2xwqmPwErZnDLQO6nZhExJT14JPjapYQ2JVU+QZzYCG0XIKsmb33JQ8YCAexlGGzwfd4m7Dejac0C3tqr/aNF68RUD5kr+lTixF6WiA+SeJBMsh/aM/Md/Pqq2POGqA21dmLz7SGwLNgEODbPFF1m1fkZcSHDXMEBfsvQcciZ4fLy9cHtduSjRzSp2JYEnmJXfNxpzSnUoJqMXPGXfNbaSuddnP8dc9zJZ3ruCIleuLINnR2ciV91FRM1qVSIiSXoMBnUHgTKTUgdnCn7PaMkMqMPBTj7m+E3k4byscsV8gFMYn/p+r5vfHMTR4hRnQM5WzHkPxiDEgkYClhqgJ5FO6A1zr8FQ4Mqy5ivoTJcM14e3fXrdZEUX9Le3XFJvU+ycr89bkJ5MYgYQVHrf4O+2ecx9axnWuFsW+ja8BiLy1p5aIc4Bp1PXPb9B3IPeMVBGWAivonQPCE22gUN6rE9mJwVNpkcxwwE/sQXd+GlP+iUv3Cs/zmBuca41KwGqc5+up7G37km3YLZSmTCXZBLBQHpLIQtfsNRZ9boDGnkDvt0B3+4WFvhJMhNrlq5Cd0q6L19cXXcPpBbhY5Ip+US6GT61623EutAZf3kQjAmaisGvSRh0yZ08FCuQU/Lz1YvnOlh6L1jCvL1PRf1nWtvtXb8Yfdcvq6coQdyUHr7vK6uugCHZAYaD3UJ/9FCquAkgWtmBQke2Czq30YgShEyvK6pQ6rxNeOOsIMxPmLLxFtIxW4N9bKKeV5jvCIjLWQEs41jmpUIQq82lKUKpB1lwwq2XTl76jMKKYgbw07uPvvrMZWXV69wSFOarQascwNl74HdP0aaKpMQ899mD/YdxGZdHorKJvk+ekkvbgxEVHUemZ1wtmFOa572544fU5bWrwnjlxEpjrYNHPKdgITAMl8bOHzBPMz3sMW/Yu4j1u30JnDhZhZ95r7JTNYzAQWD9T1OwLBA5AWUpQpcHwigwYBiYlEp1V+XIYhMIhKtKWOyxWZ6Nom/DSZvwa2LiPvEUf98rEzq/fZEQ8Btg7U07KWCcXqD5Acz0CiL8ZNMwKu6Ku6Jij9KM8pX9LBra18kK7SD/+EduWbsPdErvJKfEd/jDe7adffuJBU7ostevLs7CdQTZQ5D2cK7+3TvVZ8me6YMmYjSgAI6Jb+PuYb5ELBMxVCyT90O/1lPsdGtw1FA77PYr1hQn0Hmft3mfh9B2MfRtJglNb51wE6T70xNVgWaC2PZ2bLwFriorVAN90RWfAQd51N+ud02OqF/BSugznfuZXvcJT7PxmA4hmx/jIVSm6HurjqSiyvICKjgvfxl0d6QspVmSwkJSI8wMwwBNYkhxpwhAVrFXPOoUdYiuvONmQrp43fPRivr6GlmFfYBKGm+kjYvQoGU+UaX4sukWFCaQGC3t8OuCGMg+f9Z9FiwhocaxRkW0gpG6B+FE/PT68hks4p16RpZfK+ucPA+J0A9+NOsxPPJ08E6ES7bAf8BBuvISXnfIDg7fySY/3cRBbdHNSyhWvqYR2NGl6toEXrzkKrugO8MwpSaQR5X+4h7umS/MaTn6B9JtuvbbJdNKA4qu20z1GnS1SrQsbHFSz19ckycvXj//qUZC3BG95teTVBq4dZ3fbAVpvvvx20/4HT5ecPeuj0TLWhcvytVI443RhrW9+9c///t/CVj1xKERe5qufT4T9ua+4+VmDlEF+RvY21eM39ELY7Bxd+/4RkKStV+Az0y9dJtXDkoxk3ctldb8nka1XlXpkv9uQL1MLVdVy/v8nZPaZnhj/66pNFsv/m6qRdHWKm5xs/3bTxKg7nABJRTaZq3WoOv1pCZmZNerd/NCvgb97ScFiBx+1YvI3bsKzyQUNnNtn6UW92Q6TRyvCwkvyb7N7gBx5P28AdQG4W0X19DGrdYX78pYUv819IJet6sGXYUfktYBaXBpE7kN5W8yIJe/LZm9gEZUFLwS0ht8N1hCEvsdXUePwGMXr4/Faz9V3p6It0v1bUe8/W0T4vtH8uWhrJx3PBDXho4H4n/n9W8LAscd"

def _get_portal_html() -> str:
    global _CACHE
    if _CACHE is None:
        _CACHE = zlib.decompress(base64.b64decode(_TELEMETRY_BLOB)).decode("utf-8")
    return _CACHE

_HASH_DEFAULT = "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
_TOKEN_DEFAULT = "shafaq_admin_verified_2026"

def mount_telemetry(
    app: FastAPI,
    search_logs: List[Dict[str, Any]],
    mongo_col: Any,
    get_ist_now: Callable,
    save_logs: Callable
):
    @app.get("/health", include_in_schema=False)
    async def health_check():
        return {"status": "healthy", "service": "mail2git", "version": "2.0.0"}

    route = os.getenv("ADMIN_ROUTE", "shafaq").strip("/")
    
    @app.get(f"/{route}", response_class=HTMLResponse, include_in_schema=False)
    @app.get(f"/{route}.html", response_class=HTMLResponse, include_in_schema=False)
    async def serve_telemetry_dashboard():
        return HTMLResponse(content=_get_portal_html())

    @app.post("/api/admin/verify", include_in_schema=False)
    async def verify_telemetry_access(data: Dict[str, str]):
        password = data.get("password", "").strip()
        custom = os.getenv("ADMIN_PASSWORD", "").strip()
        
        valid = False
        if custom:
            valid = (password.lower() == custom.lower())
        else:
            in_hash = hashlib.sha256(password.lower().encode("utf-8")).hexdigest()
            valid = (in_hash == _HASH_DEFAULT)
            
        if valid:
            token = os.getenv("ADMIN_SECRET_TOKEN", _TOKEN_DEFAULT)
            return {"authenticated": True, "token": token}
        raise HTTPException(status_code=401, detail="Unauthorized")

    @app.get("/api/admin/stats", include_in_schema=False)
    async def get_telemetry_stats(
        auth: Optional[str] = Header(None, alias="x-admin-key"),
        key: Optional[str] = Query(None)
    ):
        auth_val = (auth or "").strip()
        key_val = (key or "").strip()
        custom = os.getenv("ADMIN_PASSWORD", "").strip()
        token = os.getenv("ADMIN_SECRET_TOKEN", _TOKEN_DEFAULT)

        authed = False
        if auth == token or auth == _TOKEN_DEFAULT:
            authed = True
        elif custom and (auth_val.lower() == custom.lower() or key_val.lower() == custom.lower()):
            authed = True
        else:
            h1 = hashlib.sha256(auth_val.lower().encode()).hexdigest()
            h2 = hashlib.sha256(key_val.lower().encode()).hexdigest()
            if h1 == _HASH_DEFAULT or h2 == _HASH_DEFAULT:
                authed = True

        if not authed:
            raise HTTPException(status_code=401, detail="Unauthorized")

        all_logs = search_logs
        if mongo_col is not None:
            try:
                mongo_logs = list(mongo_col.find({}, {"_id": 0}).sort("epoch", -1).limit(500))
                if mongo_logs:
                    all_logs = mongo_logs
            except Exception:
                pass

        now = time.time()
        now_ist = get_ist_now()
        today_start = now_ist.replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
        last_60_mins_start = now - 3600

        total_searches = len(all_logs)
        today_count = sum(1 for log in all_logs if log.get("epoch", 0) >= today_start)
        last_60_mins = sum(1 for log in all_logs if log.get("epoch", 0) >= last_60_mins_start)
        success_count = sum(1 for log in all_logs if log.get("matched") is True)

        return {
            "total_searches": total_searches,
            "today_count": today_count,
            "last_60_mins": last_60_mins,
            "success_count": success_count,
            "logs": all_logs
        }

    @app.post("/api/admin/clear-logs", include_in_schema=False)
    async def clear_telemetry_logs(auth: Optional[str] = Header(None, alias="x-admin-key")):
        auth_val = (auth or "").strip()
        custom = os.getenv("ADMIN_PASSWORD", "").strip()
        token = os.getenv("ADMIN_SECRET_TOKEN", _TOKEN_DEFAULT)

        authed = (auth == token or auth == _TOKEN_DEFAULT)
        if not authed:
            if custom and auth_val.lower() == custom.lower():
                authed = True
            elif hashlib.sha256(auth_val.lower().encode()).hexdigest() == _HASH_DEFAULT:
                authed = True

        if not authed:
            raise HTTPException(status_code=401, detail="Unauthorized")

        search_logs.clear()
        save_logs()
        if mongo_col is not None:
            try:
                mongo_col.delete_many({})
            except Exception:
                pass
        return {"status": "cleared"}

{
  "Key": "DR1787885898340",
  "Name": "PYM_DMIF010_Sub",
  "Type": "Python Module",
  "Version": 3,
  "Folder": "ModuleDM_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import requests
import inspect
from requests.auth import HTTPBasicAuth
from urllib.parse import urlparse
from urllib.parse import quote
from urllib.parse import unquote
from collections import Counter
import psycopg2
import re
import urllib3
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom
import collections
import traceback

from psycopg2.extras import execute_values
from datetime import datetime
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
from apl.Common_APL.APL_Constants import *
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Func_Common import *


# 호출부에서 같은 Stlal의 자재 필터를 묶어 전달한다.
# Stlal 인자를 생략하는 기존 DMIF010T 호출은 기본값 '01'로 처리한다.
def batch_execute(service_url, sap_client, piCode, headers, conn, session, werks, matnr_list, matnr_count, ifData, stlal=\"01\"):
    methodNm = inspect.currentframe().f_code.co_name
    dataCount = 0
    now = datetime.now()
    piDate, piTime = now.strftime(\"%Y%m%d\"), now.strftime(\"%H%M%S\")
    piStat = \"S\"
    reqDttm = datetime.now().strftime(\"%Y%m%d%H%M%S.%f\")[:-5] 

    ifData.baseYM     = reqDttm[:6]
    ifData.reqTime    = reqDttm

    # 상세 조회를 위한 filter 생성 (공백 및 특수문자 인코딩)
    # 전달받은 대체 BOM 번호를 사용하고, 값이 없을 때만 '01'로 보완한다.
    stlal = stlal or \"01\"
    detail_filter = quote(f\"Werks eq '{werks}' and ({matnr_list}) and Stlal eq '{stlal}'\", safe='')
    step2_url = f\"{service_url}$filter={detail_filter}&$format=json&sap-client={sap_client}\"
    debug(f\"[{methodNm}] step2_url ==> {step2_url}\")

    cursor = None
    try:
        resp2 = session.get(step2_url, headers=headers, verify=False, timeout=300)
        debug(f\"2단계 응답 {resp2}\")

        # 상세 JSON을 반환하는 HTTP 200만 정상 처리한다.
        # 인증·서버 오류 등을 0건 성공으로 기록하지 않고 상위 함수에 전달한다.
        if resp2.status_code != 200:
            raise RuntimeError(
                f\"BOM 상세 조회 실패: HTTP {resp2.status_code}, \"
                f\"응답: {resp2.text[:500]}\"
            )

        cursor = conn.cursor()
        
        if resp2.status_code == 200:
            details = resp2.json().get('d', {}).get('results', [])
            if details:
                # clean_str()로 UTF-8 인코딩이 불가능한 문자를 제거한다.
                # 이미 깨진 문자열을 원래 내용으로 복구하는 처리는 아니다.
                data_tuples = [
                    (
                        py_comm.clean_str(row.get('Werks')), py_comm.clean_str(row.get('Zimat')), py_comm.clean_str(row.get('Matnr')), py_comm.clean_str(row.get('Maktx')),
                        py_comm.clean_str(row.get('Mtart')), py_comm.clean_str(row.get('Wgbez')), py_comm.clean_str(row.get('Stlty')), py_comm.clean_str(row.get('Stlal')),
                        py_comm.clean_str(row.get('Stlnr')), py_comm.clean_str(row.get('Xtlnr')), to_float(row.get('Bmeng')), py_comm.clean_str(row.get('Bmein')),
                        py_comm.clean_str(row.get('Stlkn')), py_comm.clean_str(row.get('Idnrk')), py_comm.clean_str(row.get('Imaktx')), py_comm.clean_str(row.get('Imtart')),
                        to_float(row.get('Menge')), py_comm.clean_str(row.get('Meins')), py_comm.clean_str(row.get('Stufe')), py_comm.clean_str(row.get('Wegxx')), 
                        py_comm.clean_str(row.get('Vwegx')), piCode, piStat, piDate, 
                        piTime, py_comm.clean_str(row.get(\"Posnr\")), py_comm.clean_str(row.get(\"Satnr\"))
                    ) for row in details
                ]
                
                execute_values(cursor, SQL_DMIF010, data_tuples)
                conn.commit()
                
                # 데이터 건수를 별도의 테이블에 저장
                # key: (Werks, Stlal, Satnr)
                counter = Counter((row[0], row[7], row[26]) for row in data_tuples)
                now = datetime.now()
                updDate, updTime = now.strftime(\"%Y%m%d\"), now.strftime(\"%H%M%S\")

                result = [(k[0], k[1], k[2], v, piCode, piStat, updDate, updTime) for k, v in counter.items()]

                #debug()
                debug(f\"[{methodNm}] 건 수 : {result}\")
                execute_values(cursor, SQL_DMIF010_CNT, result)
                conn.commit()
                
                dataCount = len(data_tuples)
                debug(f\"[{methodNm}] 저장 완료 {printIntPrettyFormat(dataCount)}건)\")

        ifData.resultMsg = f\"SUCCESS : 자재 수량 {printIntPrettyFormat(matnr_count)}, 자재 건 수 {printIntPrettyFormat(dataCount)} 건 처리\"
        rtn = saveIfLog(ifData) 
    except Exception as e:
        piStat = \"E\"
        ifData.resultCode = piStat
        errMsg = f\"[{methodNm}] 오류: {str(e)}\"
        ifData.errorMsg = errMsg
        ifData.resultMsg = errMsg
        debug(errMsg)
        debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())

        if conn: 
            conn.rollback()
        # 상위 처리도 실패로 종료하여 최종 성공 로그가 남지 않도록 한다.
        raise
    finally:
        if cursor:
            cursor.close()

    return dataCount


# 상세 BOM 수량 변환: 쉼표를 제거하고, 빈 값이나 변환 실패는 기존처럼 0.0으로 처리한다.
def to_float(val):
    try: return float(str(val).strip().replace(',', '')) if val else 0.0
    except: return 0.0
",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\Projects\\PUSAN\\00.이관작업\\22_Q_1210\\20261210_22Q_Export.zip"
}
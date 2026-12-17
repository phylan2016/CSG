{
  "Key": "DR1773292200380",
  "Name": "PYM_DMIF002",
  "Type": "Python Module",
  "Version": 16,
  "Folder": "ModuleDM_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "sourceCode": "import psycopg2
import inspect
from psycopg2.extras import execute_values
import re
#import traceback
from datetime import datetime
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom

from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
#from apl.ModuleDM_APL.APL_SetRespDM import *
from ultra.openapi.ModuleDM.OpenApiDM import ResWCenterInfoSet;
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *

# ==================== DM-IF002 워크센타 수신 Python ====================
def processDMIF002_Python(wflNm, instanceNm, piCode, resCode, baBody):
    methodNm = inspect.currentframe().f_code.co_name

    
    # 1. 초기화 및 시간 설정
    strBody = baBody.decode(\"UTF-8\")
    now = datetime.now()
    piDate  = now.strftime(\"%Y%m%d\")
    piTime  = now.strftime(\"%H%M%S\")

    piStat = \"S\"
    totalRows, upsetRows = 0, 0
    errMsg = \"\"

    debug(f\"[{methodNm}] START | instanceNm: {instanceNm}\")
    
    # 2. I/F Log 객체 생성
    \"\"\"
    ifData = IfData_TI()
    reqDttm = now.strftime(\"%Y%m%d%H%M%S.%f\")[:-5] 
    ifData.traceID    = reqDttm[:8] + getTraceID()
    ifData.piCode, ifData.baseYM, ifData.reqTime = piCode, reqDttm[:6], reqDttm
    ifData.resultCode, ifData.resultMsg = \"S\", \"SUCCESS\"
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)
    
    # 3. response body JSON 파싱
    try:
        udr = setCreateResUdr(strBody, ResWCenterInfoSet());
        items = udr.d.results if (udr and udr.d and udr.d.results) else []
    except Exception as e:
        items = []
        ifData.errorData = strBody
        debug(f\"[{methodNm}] JSON 파싱 에러: {str(e)}\")

    if not items:
        piStat = \"E\"
        ifData.resultCode, ifData.resultMsg = \"E\", \"JSON Parse Error or No Data\"
        debug(f\"[{methodNm}] JSON Parse Error or No Data..\")
    else:
        totalRows = len(items)
        debug(f\"[{methodNm}] \" + str(instanceNm) + \" jsonDecodeUdr 후 udr => \" + str(type(udr)))
        
        conn = None
        cursor = None
        
        try:
            # 4. JDBC 파싱 및 연결 (정규식 및 그룹 이름 활용)
            debug(f\"[{methodNm}] Getting JDBC connection string...\")
            #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MES, piCode)
            #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MESEDU, piCode)
            conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)

            cursor = conn.cursor()
            debug(f\"[{methodNm}] DB Connection SUCCESS\")
            
            # 7. 신규 데이터 가공 및 Bulk Insert(Upset)
            tem_lst = [
                (
                    item.Werks, item.Arbpl, item.Ktext, item.Begzt, item.Endzt, item.Pause, item.Stand, item.Kostl, 
                    item.Lgort, item.Lvorm, 
                    ifData.piCode, piDate, piTime, \"S\"
                ) for item in items
            ]

            # Insert 작업
            debug(f\"[{methodNm}] Update/Insert 실행\")
            execute_values(cursor, SQL_DMIF002_PY, tem_lst, page_size=1000)
            #upsetRows = cursor.rowcount
            upsetRows = len(tem_lst)
            debug(f\"[{methodNm}] Update/Insert : {upsetRows} rows\")
            conn.commit()
            debug(f\"[{methodNm}] Commit 완료\")
            ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(upsetRows)} 건 처리\"
        except Exception as e: 
            piStat = \"E\"
            errMsg = f\"[{methodNm}] 에러 발생 !!!! 에러 메세지 : \" + str(e)
            ifData.resultMsg = errMsg
            debug(errMsg)
            if conn: conn.rollback()
            debug(f\"[{methodNm}] Critical Error: {str(e)}\")
            #debug(traceback.format_exc())
        finally: 
            if cursor:
                debug(f\"[{methodNm}] Closing cursor...\")
                cursor.close()
            if conn: 
                debug(f\"[{methodNm}] Closing connection...\")
                conn.close()
            debug(f\"[{methodNm}] Database resources cleaned up\")

    # 9. 최종 로그 저장 및 반환
    debug(f\"[{methodNm}] DB Update/Insert 건수: {upsetRows}\")
    
    ifData.resultCode = piStat
    ifData.resData = strBody
    rtn = saveIfLog(ifData)
    debug(f\"[{methodNm}] END | 처리결과: {piStat} | Update/Insert 건수: {upsetRows}\")
    
    return",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a\\Configuration.zip"
}
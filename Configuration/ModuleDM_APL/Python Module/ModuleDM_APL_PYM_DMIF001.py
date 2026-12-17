{
  "Key": "DR1773215209780",
  "Name": "PYM_DMIF001",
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
from ultra.openapi.ModuleDM.OpenApiDM import ResFLocationSet;
from ultra.Common_Ultra.UFL_Audit import IfData_TI
from apl.Common_APL.APL_Constants import *


# ==================== DM-IF001 기능위치 수신 Python ====================
def processDMIF001_Python(wflNm, instanceNm, piCode, resCode, baBody):
    methodNm = inspect.currentframe().f_code.co_name
    
    
    # 1. 초기화 및 시간 설정
    strBody = baBody.decode(\"UTF-8\")
    now = datetime.now()
    piDate  = now.strftime(\"%Y%m%d\")
    piTime  = now.strftime(\"%H%M%S\")

    piStat = \"S\"
    rows_del, rows_ins ,  totalRows_ins = 0, 0, 0
    errMsg = \"\"

    debug(f\"[{methodNm}] START | instanceNm: {instanceNm}\")
    
    # 2. I/F Log 객체 생성
    \"\"\"
    ifData = IfData_TI()
    reqDttm = now.strftime(\"%Y%m%d%H%M%S.%f\")[:-5] 
    ifData.traceID    = reqDttm[:8] + getTraceID()
    ifData.piCode, ifData.baseYM, ifData.reqTime = piCode, reqDttm[:6], reqDttm
    ifData.resultCode, ifData.resultMsg = \"S\", \"SUCCESS\"
    ifData.instance = instanceNm
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)
    
    # 3. response body JSON 파싱
    try:
        udr = setCreateResUdr(strBody, ResFLocationSet());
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
        totalRows_ins = len(items)
        debug(f\"[{methodNm}] {str(instanceNm)} jsonDecodeUdr 후 udr => {str(type(udr))}\")
        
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
            
            # 5. 응답 Data 중 첫번째 Data에서 사업장코드(werks 가져오기)
            werks = items[0].WERKS
                    
            # 6. 기존 데이터 삭제
            debug(f\"[{methodNm}] Insert 전 사업장 별 기존 데이터 삭제\")
            debug(f\"[{methodNm}] 삭제대상 사업장(werks) : {werks}\")
            cursor.execute(SQL_DMIF001_DEL, (werks,))
            rows_del = cursor.rowcount
            debug(f\"[{methodNm}] Insert 전 기존 데이터 {str(rows_del)} 삭제\")
            
            # 7. 신규 데이터 가공 및 Bulk Insert
            tem_lst = [
                (
                    item.WERKS, item.TPLNR, item.PLTXT, item.HERST, item.LEVEL, item.LVCD, item.LVTXT, item.PROCESS, item.TPLMA, item.ARBPL, 
                    item.LVORM, item.AEDAT, item.AEZET, item.ZZ_DATUV, item.ZZ_ASSYLINE, item.ZZ_REMARK,
                    piDate, piTime, ifData.piCode, \"S\"
                ) for item in items
            ]
                    
            # Insert 작업
            debug(f\"[{methodNm}] Insert 실행\")
            execute_values(cursor, SQL_DMIF001_INS, tem_lst, page_size=1000)
            debug(f\"[{methodNm}] inserted: {str(totalRows_ins)} rows\")
            
            debug(f\"[{methodNm}] master.fn_dmbs_post_funcloc_master() 함수 실행\")
            cursor.execute(SQL_DMIF001_FUNC)
            debug(f\"[{methodNm}] master.fn_dmbs_post_funcloc_master() 함수 처리 완료\")
            
            conn.commit()
            resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(len(tem_lst))} 건 처리\"
            debug(f\"[{methodNm}] Commit 완료, {resultMsg}\")
            ifData.resultMsg = resultMsg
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
    debug(f\"[{methodNm}] DB DELETE 건수: {str(rows_del)} INSERT 건수: {str(totalRows_ins)}\")
    
    ifData.resultCode = piStat
    ifData.resData = strBody
    rtn = saveIfLog(ifData)
    debug(f\"[{methodNm}] END | 처리결과: {piStat} | Ins: {totalRows_ins}\")
    
    return",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\Projects\\PUSAN\\00.이관작업\\22_Q_1210\\20261210_22Q_Export.zip"
}
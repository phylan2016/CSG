{
  "Key": "DR1764115647365",
  "Name": "PYM_DMIF003",
  "Type": "Python Module",
  "Version": 19,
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
import time
from datetime import datetime
import json
#import traceback
import re
import python.Common_APL.PYM_Func_Common  as py_comm
import python.Database_APL.PYM_DBConn_Custom  as py_custom

from apl.Common_APL.APL_SetHTTP import *
from apl.Common_APL.APL_Func_Common import *
from apl.Common_APL.APL_Func_Audit import *
from apl.Database_APL.APL_DB_Constraints import *
from apl.ModuleDM_APL.APL_SQL_Functions import *
from apl.Common_APL.APL_Constants import *
#from apl.ModuleDM_APL.APL_SetRespDM import *
from ultra.openapi.ModuleDM.OpenApiDM import ResEquipmentSet;
from ultra.Common_Ultra.UFL_Audit import IfData_TI



# ==================== DM-IF003 설비 마스터 수신 Python ====================
def processDMIF003_Python(wflNm, instanceNm, piCode, resCode, baBody):
    methodNm = inspect.currentframe().f_code.co_name

    # 1. 초기화 및 시간 설정
    piStat = \"S\"
    rows_del = 0
    rows_ins = 0; totalRows_ins = 0; successCnt_ins = 0; errorCnt_ins = 0

    #piCode = \"DMIF003\"
    piDate  = datetime.now().strftime(\"%Y%m%d\")
    piTime  = datetime.now().strftime(\"%H%M%S\")

    debug(f\"[{methodNm}] START | instanceNm: \" + str(instanceNm))
    #debug(f\"[{methodNm}] Response Body: \" + str(strBody))
    
    # I/F Log 관련값 세팅
    \"\"\"
    ifData = IfData_TI()
    reqDttm = datetime.now().strftime(\"%Y%m%d%H%M%S.%f\")[:-5] 
    ifData.traceID    = reqDttm[:8] + getTraceID()
    ifData.piCode     = piCode
    ifData.baseYM     = reqDttm[:6]
    ifData.reqTime    = reqDttm
    ifData.resultCode = \"S\"
    ifData.resultMsg  = \"SUCCESS\"
    ifData.instance = instanceNm
    \"\"\"
    ifData = createIFData(wflNm, instanceNm, piCode)

    
    try:
        strBody = baBody.decode(\"UTF-8\")
    except Exception as e:
        piStat = \"E\"
        errMsg = f\"[{methodNm}] System Error: \" + str(e)
        ifData.resultMsg = \"System Error: \" + errMsg[:500]
        debug(errMsg)
        #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())
        ifData.resultCode = piStat
        ifData.resData = baBody
        rtn = saveIfLog(ifData)
        return

    # response body JSON 파싱
    udr = ResEquipmentSet()
    udr = setCreateResUdr(strBody, udr);
    debug(f\"[{methodNm}] \" + str(instanceNm) + \" jsonDecodeUdr 후 udr => \" + str(type(udr)))

    if py_comm.detect_format(strBody) != FORMAT_JSON:
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.errorData = strBody
        errMsg = f\"[{methodNm}] JSON 이외의 데이터 포맷\"
        ifData.errorMsg = errMsg
        debug(errMsg)
    elif not (udr and udr.d and udr.d.results):
        debug(f\"[{methodNm}] JSON 파싱 실패\")
        piStat = \"E\"
        ifData.resultCode = piStat
        ifData.resultMsg = \"JSON Parse Error or No Data\"
        ifData.errorData = strBody
    else:
        items = udr.d.results
        itemCount = len(items)
        debug(f\"[{methodNm}] 처리할 아이템 수: \" + str(itemCount))
        
        conn = None
        cursor = None
        
        try:
            # JDBC 연결 문자열 가져오기
            debug(f\"[{methodNm}] Getting JDBC connection string...\")
            #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MES, piCode)
            #conn = py_comm.get_db_connection(CONST_POSTGRE, CONST_MESEDU, piCode)
            conn = py_custom.getDbConnStr(CONST_POSTGRE, CONST_MES, piCode)
            
            cursor = conn.cursor()
            debug(f\"[{methodNm}] DB Connection SUCCESS\")
            
            # DB 트랜잭션 시작
            if itemCount > 0:
                werks = items[0].WERKS;
                    
                # =========== 기존 데이터 삭제 ===========
                try:
                    debug(\"Insert 전 기존 데이터 삭제\")
                    cursor.execute(SQL_DMIF003_DELETE_PY, (werks,))
                    rows_del = cursor.rowcount
                    debug(f\"[{methodNm}] \" + str(werks) + \" Insert 전 기존 데이터 \" + str(rows_del) + \" 삭제\")
                except Exception as e:
                    piStat = \"E\"
                    errMsg = \"[DELETE Error] 기존 데이터 삭제 실패: \" + str(e)
                    ifData.resultMsg = errMsg[:300]
                    raise e
                
                # =========== 신규 데이터 Insert ===========
                # Equipment 리스트 생성
                equi_tem_lst = []
                for item in items:
                    equi_tem_lst.append((
                \t\titem.WERKS, item.EQUNR, item.EQKTX, item.ARBPL, item.LINE, item.EQTYP, item.EQART, 
                \t\titem.ZSTAT, item.TXT04, item.TXT30, item.TPLNR, item.ZMAC, item.SUBMT, item.ZZ_EQ_STLV1, 
                \t\titem.ZZ_EQ_STLV2, item.ZZ_EQ_STN_TYPE, item.ZZ_EQ_STN_QTY, item.ZZ_EQ_LAY_QTY, 
                \t\titem.ZZ_EQ_INJ_QTY, item.ZZ_EQ_SCR_QTY, item.ZZ_EQ_MCHEAD, ifData.piCode, piDate, piTime, \"S\"
                    ))
                totalRows_ins = len(equi_tem_lst)
                
                try:
                    # Insert 작업
                    debug(f\"[{methodNm}] Insert 실행\")
                    # cursor.executemany(SQL_DMIF003_INSERT_PY, equi_tem_lst)
                    execute_values(cursor, SQL_DMIF003_INSERT_PY, equi_tem_lst, page_size=1000)
                    #rows_ins = cursor.rowcount
                    cursor.execute(SQL_DMIF003_SEL_CNT, (werks,))
                    rows_ins = cursor.fetchone()[0]
                    debug(f\"[{methodNm}] Equipment inserted: \" + str(rows_ins) + \" rows\")
                    
                    # 조회 건수 vs Insert 건수 검증
                    if rows_ins != totalRows_ins:
                        raise Exception(\"Insert 건수 불일치 - 조회: \" + str(totalRows_ins) + \" 건, Insert: \" + str(rows_ins) + \"건\")
                        
                except Exception as e:
                    piStat = \"E\"
                    errMsg = \"[INSERT Error] 신규 데이터 저장 실패: \" + str(e)
                    ifData.resultMsg = errMsg[:300]
                    raise e                        
                
        \t\t# =========== Commit ===========
                conn.commit()
                debug(f\"[{methodNm}] Transaction Committed Successfully\")
                successCnt_ins = rows_ins
                errorCnt_ins = 0
                
                # =========== 프로시저 호출 ===========
                try:
                    debug(f\"[{methodNm}] 프로시저 호출 시작: reo.p_eqbc_post_equip_master\")
                    cursor.execute(SQL_DMIF003_PROC)
                    conn.commit()
                    debug(f\"[{methodNm}] 프로시저 호출 완료\")
                except Exception as e:
                    piStat = \"E\"
                    errMsg = \"[PROC Error] 프로시저 호출 실패: \" + str(e)
                    ifData.resultMsg = errMsg[:300]
                    debug(f\"[{methodNm}] 프로시저 호출 실패: \" + errMsg)
            
        except psycopg2.Error as e:
            piStat = \"E\"
            errMsg = f\"[{methodNm}] PostgreSQL Error: \" + str(e)
            ifData.resultMsg = errMsg[:500]
            debug(errMsg)
            #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())
            
            if conn: 
                debug(f\"[{methodNm}] Rolling back transaction...\")
                conn.rollback()
                debug(f\"[{methodNm}] Transaction Rolled Back\")
                
        except Exception as e: 
            piStat = \"E\"
            errMsg = f\"[{methodNm}] Error: \" + str(e)
            ifData.resultMsg = errMsg
            debug(errMsg)
            #debug(f\"[{methodNm}] Traceback: \" + traceback.format_exc())
            
            if conn: 
                debug(f\"[{methodNm}] Rolling back transaction...\")
                conn.rollback()
                debug(f\"[{methodNm}] Transaction Rolled Back\")
                
        finally: 
            if cursor is not None: 
                debug(f\"[{methodNm}] Closing cursor...\")
                cursor.close()
            if conn is not None: 
                debug(f\"[{methodNm}] Closing connection...\")
                conn.close()
            debug(f\"[{methodNm}] Database resources cleaned up\")

    debug(f\"[{methodNm}] DB DELETE 완료 | 총 처리 건수: \" + str(rows_del))
    debug(f\"[{methodNm}] DB INSERT 완료 | 총 처리 건수: \" + str(totalRows_ins) + 
          \" | 성공: \" + str(successCnt_ins) + \" | 실패: \" + str(errorCnt_ins));
          
    if piStat == \"E\":
        ifData.resultCode = \"E\"
        debug(f\"[{methodNm}] piStat = E -> I/F 로그 실패 처리\")
    else:
        ifData.resultCode = \"S\"
        ifData.resultMsg = f\"SUCCESS : 총 {printIntPrettyFormat(totalRows_ins)} 건 처리\"
        debug(f\"[{methodNm}] piStat = S -> I/F 로그 성공 처리\")        
        
    ifData.resData = strBody
    rtn = saveIfLog(ifData)
    debug(f\"[{methodNm}] saveIfLog 결과: \" + str(rtn) + \" | traceID: \" + str(ifData.traceID))
    
    debug(f\"[{methodNm}] END | instanceNm: \" + instanceNm + \" | 최종 상태: \" + piStat)
    return
",
    "$Type": "dr.PythonModuleData",
    "$Version": 10.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a\\Configuration.zip"
}
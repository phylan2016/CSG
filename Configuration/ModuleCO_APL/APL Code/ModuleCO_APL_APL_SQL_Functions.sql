{
  "Key": "DR1757637496083",
  "Name": "APL_SQL_Functions",
  "Type": "APL Code",
  "Version": 8,
  "Folder": "ModuleCO_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "Definition": "
/* 부서Master(CO-IF010, CO-IF020) */
// Database : HUBIC
// Database 별로 Table 및 컬럼명 상이
// 본사(HQ)
final string SQL_CO_IF010_HQ =   
\"SELECT DEPTID as ZDEPID, DEPTNM as ZDEPNL, DEPTNM_ENG as ZDEPNE, BUKRS as BUKRS, TREE_LEVEL_NUM as ZTRELV, \" +
\"       PARENT_DEPTID as ZPARID, ORG_LEVEL as ZORGLV, ORG_DIV as ZORGTY, EFFDT_FR as ZEDTFR, EFFDT_TO as ZEDTTO, \" +
\"       EFF_STATUS as ZEFFST, STATUS as ZSTATS, '' as ZDEPLO, PICODE \" +
\"  FROM PS_ZZ_ORG_SAP_IF \" +
\" WHERE BUKRS = 'C100' \" +
\"   AND PISTAT = ? \";

final string SQL_CO_IF010_HQ_STAT = 
\"UPDATE PS_ZZ_ORG_SAP_IF \" +
\"   SET PISTAT = 'P', PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), PITIME = TO_CHAR(SYSDATE, 'HH24MISS') \" +
\" WHERE BUKRS = 'C100' \" +
\"   AND PISTAT = ? \";

final string SQL_CO_IF010_HQ_RESULT = 
\"UPDATE PS_ZZ_ORG_SAP_IF \" +
\"   SET PISTAT = DECODE(?, 'S', 'S', 'R'), PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
\"       RTN_CD = ?, RTN_MSG = ?  \" +
\" WHERE BUKRS = ? \" + 
\"   AND DEPTID = ? \" ;


// VJ
final string SQL_CO_IF010_VJ=   
\"SELECT DEPT as ZDEPID, DEPT_NM as ZDEPNL, DEPT_ENM as ZDEPNE, BUKRS as BUKRS, DEPT_LEVEL as ZTRELV, \" +
\"       PARENT_DEPT as ZPARID, ORG_LEVEL as ZORGLV, ORG_DIV as ZORGTY, '' as ZEDTFR, TO_CHAR(EFFDT, 'YYYYMMDD') as ZEDTTO, \" +
\"       EFF_STATUS as ZEFFST, STATUS as ZSTATS, '' as ZDEPLO,PICODE \" +
\"  FROM HUBICVJ.EAI_MAPPING_DEPT \" +
\" WHERE PISTAT = ? \";

final string SQL_CO_IF010_VJ_STAT = 
\"UPDATE HUBICVJ.EAI_MAPPING_DEPT \" +
\"   SET PISTAT = 'P', PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), PITIME = TO_CHAR(SYSDATE, 'HH24MISS') \" +
\" WHERE PISTAT = ? \";

final string SQL_CO_IF010_VJ_RESULT = 
\"UPDATE HUBICVJ.EAI_MAPPING_DEPT \" +
\"   SET PISTAT = DECODE(?, 'S', 'S', 'R'), PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
\"       RTN_CD = ?, RTN_MSG = ?  \" +
\" WHERE BUKRS = ? \" + 
\"   AND DEPT = ? \";


// JJ
final string SQL_CO_IF010_JJ=   
 \"SELECT DEPT_NO as ZDEPID, NM as ZDEPNL, NM_ENG as ZDEPNE, CPNY_ID as BUKRS, DEPT_LEVEL as ZTRELV, \" +
\"       PARENT_DEPT_NO as ZPARID, ORG_LEVEL as ZORGLV, ORG_DIV as ZORGTY, '' as ZEDTFR, TO_CHAR(VALID_TO_DATE, 'YYYYMMDD') as ZEDTTO, \" +
\"       EFF_STATUS as ZEFFST, STATUS as ZSTATS, LOCATION as ZDEPLO,PICODE \" +
\"  FROM EAI_MAPPING_DEPT_DEV \" +
\" WHERE PISTAT = ? \";

final string SQL_CO_IF010_JJ_STAT = 
\"UPDATE EAI_MAPPING_DEPT_DEV \" +
\"   SET PISTAT = 'P', PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), PITIME = TO_CHAR(SYSDATE, 'HH24MISS') \" +
\" WHERE PISTAT = ? \";

final string SQL_CO_IF010_JJ_RESULT = 
\"UPDATE EAI_MAPPING_DEPT_DEV \" +
\"   SET PISTAT = DECODE(?, 'S', 'S', 'R'), PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
\"       RTN_CD = ?, RTN_MSG = ?  \" +
\" WHERE CPNY_ID = ? \" + 
\"   AND DEPT_NO = ? \";


// RJ(JJ2)
final string SQL_CO_IF010_RJ=   
 \"SELECT DEPT_NO as ZDEPID, NM as ZDEPNL, NM_ENG as ZDEPNE, CPNY_ID as BUKRS, DEPT_LEVEL as ZTRELV, \" +
\"       PARENT_DEPT_NO as ZPARID, ORG_LEVEL as ZORGLV, ORG_DIV as ZORGTY, '' as ZEDTFR, TO_CHAR(VALID_TO_DATE, 'YYYYMMDD') as ZEDTTO, \" +
\"       EFF_STATUS as ZEFFST, STATUS as ZSTATS, LOCATION as ZDEPLO,PICODE \" +
\"  FROM EAI_MAPPING_DEPT_DEV \" +
\" WHERE PISTAT = ? \";

final string SQL_CO_IF010_RJ_STAT = 
\"UPDATE EAI_MAPPING_DEPT_DEV \" +
\"   SET PISTAT = 'P', PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), PITIME = TO_CHAR(SYSDATE, 'HH24MISS') \" +
\" WHERE PISTAT = ? \";

final string SQL_CO_IF010_RJ_RESULT = 
\"UPDATE EAI_MAPPING_DEPT_DEV \" +
\"   SET PISTAT = DECODE(?, 'S', 'S', 'R'), PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
\"       RTN_CD = ?, RTN_MSG = ? \" +
\" WHERE CPNY_ID = ? \" + 
\"   AND DEPT_NO = ? \";


// QD
final string SQL_CO_IF010_QD=   
 \"SELECT DEPT as ZDEPID, DEPT_NM as ZDEPNL, DEPT_ENM as ZDEPNE, BUKRS as BUKRS, DEPT_LEVEL as ZTRELV, \" +
\"       PARENT_DEPT as ZPARID, ORG_LEVEL as ZORGLV, ORG_DIV as ZORGTY, '' as ZEDTFR, TO_CHAR(EFFDT, 'YYYYMMDD') as ZEDTTO, \" +
\"       EFF_STATUS as ZEFFST, STATUS as ZSTATS, '' as ZDEPLO,PICODE \" +
\"  FROM EAI_MAPPING_DEPT \" +
\" WHERE PISTAT = ? \";

final string SQL_CO_IF010_QD_STAT = 
\"UPDATE EAI_MAPPING_DEPT \" +
\"   SET PISTAT = 'P', PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), PITIME = TO_CHAR(SYSDATE, 'HH24MISS') \" +
\" WHERE PISTAT = ? \";

final string SQL_CO_IF010_QD_RESULT = 
\"UPDATE EAI_MAPPING_DEPT \" +
\"   SET PISTAT = DECODE(?, 'S', 'S', 'R'), PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
\"       RTN_CD = ?, RTN_MSG = ?  \" +
\" WHERE BUKRS = ? \" + 
\"   AND DEPT = ? \" ;

// SH
final string SQL_CO_IF010_SH =   
\"SELECT DEPTID as ZDEPID, DEPTNM as ZDEPNL, DEPTNM_ENG as ZDEPNE, BUKRS as BUKRS, TREE_LEVEL_NUM as ZTRELV, \" +
\"       PARENT_DEPTID as ZPARID, ORG_LEVEL as ZORGLV, ORG_DIV as ZORGTY, EFFDT_FR as ZEDTFR, EFFDT_TO as ZEDTTO, \" +
\"       EFF_STATUS as ZEFFST, STATUS as ZSTATS, '' as ZDEPLO, PICODE \" +
\"  FROM PS_ZZ_ORG_SAP_IF \" +
\" WHERE BUKRS = 'S100' \" +
\"   AND PISTAT = ? \";

final string SQL_CO_IF010_SH_STAT = 
\"UPDATE PS_ZZ_ORG_SAP_IF \" +
\"   SET PISTAT = 'P', PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), PITIME = TO_CHAR(SYSDATE, 'HH24MISS') \" +
\" WHERE BUKRS = 'S100' \" +
\"   AND PISTAT = ? \";


/* 코스트센터 Master(CO00500) */
// Database : HUBIC
final string SQL_COIF030=   
\"MERGE INTO PS_HA_COSTCENTER_IF T \" +
\"USING ( \" +
\"    SELECT :1 AS ZIFCD, :2 AS SERVICE_ID, :3 AS COMPANY_ID, :4 AS COSTCT, :5 AS COSTCT_NM_ENG, \" +
\"           :6 AS COSTCT_NM_KOR, :7 AS PLANT, :8 AS WORKCT, :9 AS WORKCT_NM, :10 AS COSTCT_CATEGORY, \" +
\"           TO_DATE(:11, 'YYYYMMDD') AS EFF_START_DT, TO_DATE(:12, 'YYYYMMDD') AS EFF_END_DT, \" + 
\"           :13 AS REMARK, :14 AS ADD_USER_ID, TO_DATE(:15, 'YYYYMMDD') AS ADD_DTTM, \" +
\"           :16 AS UPD_USER_ID, TO_DATE(:17, 'YYYYMMDD') AS UPD_DTTM, :18 AS IF_FLAG, \" + 
\"           :19 AS ERRORMSG, :20 AS PICODE, \" +
\"           :21 AS PISTAT, :22 AS PIDATE, :23 AS PITIME \" +
\"    FROM dual \" +
\") S \" +
\"ON (T.ZIFCD = S.ZIFCD) \" +
\"WHEN MATCHED THEN \" +
\"    UPDATE SET \" +
\"        T.SERVICE_ID=S.SERVICE_ID,       T.COMPANY_ID=S.COMPANY_ID, \" +
\"        T.COSTCT=S.COSTCT,               T.COSTCT_NM_ENG=S.COSTCT_NM_ENG, \" +
\"        T.COSTCT_NM_KOR=S.COSTCT_NM_KOR, T.COSTCT_CATEGORY=S.COSTCT_CATEGORY, \" +
\"        T.EFF_START_DT=S.EFF_START_DT,   T.EFF_END_DT=S.EFF_END_DT, \" +
\"        T.REMARK=S.REMARK,               T.IF_FLAG=S.IF_FLAG, \" +
\"        T.ERRORMSG=S.ERRORMSG,           T.ADD_USER_ID=S.ADD_USER_ID, \" +
\"        T.ADD_DTTM=S.ADD_DTTM,           T.UPD_USER_ID=S.UPD_USER_ID, \" +
\"        T.UPD_DTTM=S.UPD_DTTM,           T.PICODE=S.PICODE, \" +
\"        T.PISTAT=S.PISTAT,               T.PIDATE=S.PIDATE, \" +
\"        T.PITIME=S.PITIME,               T.PLANT=S.PLANT, \" +
\"        T.WORKCT=S.WORKCT,               T.WORKCT_NM=S.WORKCT_NM \" +
\"WHEN NOT MATCHED THEN \" +
\"    INSERT (ZIFCD, SERVICE_ID, COMPANY_ID, COSTCT, COSTCT_NM_KOR, COSTCT_NM_ENG, COSTCT_CATEGORY, EFF_START_DT, EFF_END_DT, REMARK, \" +
\"            IF_FLAG, ERRORMSG, ADD_USER_ID, ADD_DTTM, UPD_USER_ID, UPD_DTTM, PICODE, PISTAT, PIDATE, PITIME, \" +
\"            PLANT, WORKCT, WORKCT_NM) \" +
\"    VALUES (S.ZIFCD, S.SERVICE_ID, S.COMPANY_ID, S.COSTCT, S.COSTCT_NM_KOR, S.COSTCT_NM_ENG, S.COSTCT_CATEGORY, S.EFF_START_DT, S.EFF_END_DT, S.REMARK, \" +
\"            S.IF_FLAG, S.ERRORMSG, S.ADD_USER_ID, S.ADD_DTTM, S.UPD_USER_ID, S.UPD_DTTM, S.PICODE, S.PISTAT, S.PIDATE, S.PITIME, \" +
\"            S.PLANT, S.WORKCT, S.WORKCT_NM) \";

/* 코스트센터 부서매핑(CO00510) */
// Database : HUBIC
final string SQL_COIF040 =   
\"MERGE INTO PS_HA_COSTCT_DEPT_IF T \" +
\"USING ( \" +
\"    SELECT :1 AS ZIFCD, :2 AS SERVICE_ID, :3 AS COMPANY_ID, :4 AS DEPT, :5 AS COSTCT, \" +
\"           :6 AS COSTCT_NM, TO_DATE(:7, 'YYYYMMDD') AS EFF_START_DT, :8 AS ADD_USER_ID, \" + 
\"           TO_DATE(:9, 'YYYYMMDD') AS ADD_DTTM, :10 AS UPD_USER_ID, \" +
\"           TO_DATE(:11, 'YYYYMMDD') AS UPD_DTTM, :12 AS IF_FLAG, :13 AS PLANT, \" + 
\"           :14 AS WORKCT, :15 AS WORKCT_NM, \" +
\"           :16 AS ERRORMSG, :17 AS PICODE, :18 AS PISTAT, :19 AS PIDATE, :20 AS PITIME \" +
\"      FROM dual \" +
\") S \" +
\"ON (T.ZIFCD = S.ZIFCD) \" +
\"WHEN MATCHED THEN \" +
\"    UPDATE SET \" +
\"        T.SERVICE_ID=S.SERVICE_ID, \" +
\"        T.COMPANY_ID=S.COMPANY_ID, T.DEPT=S.DEPT, \" +
\"        T.COSTCT=S.COSTCT, T.COSTCT_NM=S.COSTCT_NM, \" +
\"        T.PLANT=S.PLANT, T.WORKCT=S.WORKCT, \" +
\"        T.WORKCT_NM=S.WORKCT_NM, T.EFF_START_DT=S.EFF_START_DT, \" +
\"        T.IF_FLAG=S.IF_FLAG, T.ERRORMSG=S.ERRORMSG, \" +
\"        T.ADD_USER_ID=S.ADD_USER_ID, T.ADD_DTTM=S.ADD_DTTM, \" +
\"        T.UPD_USER_ID=S.UPD_USER_ID, T.UPD_DTTM=S.UPD_DTTM, \" +
\"        T.PICODE=S.PICODE, T.PISTAT=S.PISTAT, \" +
\"        T.PIDATE=S.PIDATE, T.PITIME=S.PITIME \" +
\"WHEN NOT MATCHED THEN \" +
\"    INSERT (ZIFCD, SERVICE_ID, COMPANY_ID, DEPT, COSTCT, COSTCT_NM, PLANT, WORKCT, WORKCT_NM, EFF_START_DT, \" +
\"            IF_FLAG, ERRORMSG, ADD_USER_ID, ADD_DTTM, UPD_USER_ID, UPD_DTTM, PICODE, PISTAT, PIDATE, PITIME) \" +
\"    VALUES (S.ZIFCD, S.SERVICE_ID, S.COMPANY_ID, S.DEPT, S.COSTCT, S.COSTCT_NM, S.PLANT, S.WORKCT, S.WORKCT_NM, S.EFF_START_DT, \" +
\"            S.IF_FLAG, S.ERRORMSG, S.ADD_USER_ID, S.ADD_DTTM, S.UPD_USER_ID, S.UPD_DTTM, S.PICODE, S.PISTAT, S.PIDATE, S.PITIME) \";

//== 임시로 ==

// ==================== 사원 XMLTABLE 기반 Bulk UPDATE SQL ====================

// HQ
final string SQL_MERGE_XML_HQ = 
    \"MERGE INTO PS_ZZ_EMPL_SAP_IF T \" +
    \"USING ( \" +
    \"    SELECT ZRTNCD, ZRTNMG, BUKRS, ZEMPID \" +
    \"      FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            ZRTNCD VARCHAR2(1)   PATH 'zrtncd', \" +
    \"            ZRTNMG VARCHAR2(20)  PATH 'zrtnmg', \" +
    \"            BUKRS  VARCHAR2(4)   PATH 'bukrs', \" +
    \"            ZEMPID VARCHAR2(20)  PATH 'zempid' \" +
    \"    ) \" +
    \") M \" +
    \"ON (T.BUKRS = M.BUKRS AND T.EMPLID = M.ZEMPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        T.PISTAT = DECODE(M.ZRTNCD, 'S', 'S', 'E'), \" +
    \"        T.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        T.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
    \"        T.RTN_CD = M.ZRTNCD, \" +
    \"        T.RTN_MSG = M.ZRTNMG \" +
    \"     WHERE T.BUKRS = 'C100' AND T.PISTAT = 'P'\";


// VJ

final string SQL_MERGE_XML_VJ = 
    \"MERGE INTO HUBICVJ.EAI_MAPPING_EMP T \" +
    \"USING ( \" +
    \"    SELECT ZRTNCD, ZRTNMG, BUKRS, ZEMPID \" +
    \"      FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            ZRTNCD VARCHAR2(1)   PATH 'zrtncd', \" +
    \"            ZRTNMG VARCHAR2(20)  PATH 'zrtnmg', \" +
    \"            BUKRS  VARCHAR2(4)   PATH 'bukrs', \" +
    \"            ZEMPID VARCHAR2(20)  PATH 'zempid' \" +
    \"    ) \" +
    \") M \" +
    \"ON (T.BUKRS = M.BUKRS AND T.EMPID = M.ZEMPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        T.PISTAT = DECODE(M.ZRTNCD, 'S', 'S', 'E'), \" +
    \"        T.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        T.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
    \"        T.RTN_CD = M.ZRTNCD, \" +
    \"        T.RTN_MSG = M.ZRTNMG \" +
    \"     WHERE T.PISTAT = 'P'\";


// JJ

final string SQL_MERGE_XML_JJ = 
    \"MERGE INTO EAI_MAPPING_EMP_DEV T \" +
    \"USING ( \" +
    \"    SELECT ZRTNCD, ZRTNMG, BUKRS, ZEMPID \" +
    \"      FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            ZRTNCD VARCHAR2(1)   PATH 'zrtncd', \" +
    \"            ZRTNMG VARCHAR2(20)  PATH 'zrtnmg', \" +
    \"            BUKRS  VARCHAR2(4)   PATH 'bukrs', \" +
    \"            ZEMPID VARCHAR2(20)  PATH 'zempid' \" +
    \"    ) \" +
    \") M \" +
    \"ON (T.CPNY_ID = M.BUKRS AND T.PERSON_ID = M.ZEMPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        T.PISTAT = DECODE(M.ZRTNCD, 'S', 'S', 'E'), \" +
    \"        T.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        T.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
    \"        T.RTN_CD = M.ZRTNCD, \" +
    \"        T.RTN_MSG = M.ZRTNMG \" +
    \"     WHERE T.PISTAT = 'P'\";


// RJ

final string SQL_MERGE_XML_RJ = 
    \"MERGE INTO EAI_MAPPING_EMP T \" +
    \"USING ( \" +
    \"    SELECT ZRTNCD, ZRTNMG, BUKRS, ZEMPID \" +
    \"      FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            ZRTNCD VARCHAR2(1)   PATH 'zrtncd', \" +
    \"            ZRTNMG VARCHAR2(20)  PATH 'zrtnmg', \" +
    \"            BUKRS  VARCHAR2(4)   PATH 'bukrs', \" +
    \"            ZEMPID VARCHAR2(20)  PATH 'zempid' \" +
    \"    ) \" +
    \") M \" +
    \"ON (T.BUKRS = M.BUKRS AND T.EMPID = M.ZEMPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        T.PISTAT = DECODE(M.ZRTNCD, 'S', 'S', 'E'), \" +
    \"        T.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        T.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
    \"        T.RTN_CD = M.ZRTNCD, \" +
    \"        T.RTN_MSG = M.ZRTNMG \" +
    \"     WHERE T.PISTAT = 'P'\";

// QD

final string SQL_MERGE_XML_QD = 
    \"MERGE INTO EAI_MAPPING_EMP T \" +
    \"USING ( \" +
    \"    SELECT ZRTNCD, ZRTNMG, BUKRS, ZEMPID \" +
    \"      FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            ZRTNCD VARCHAR2(1)   PATH 'zrtncd', \" +
    \"            ZRTNMG VARCHAR2(20)  PATH 'zrtnmg', \" +
    \"            BUKRS  VARCHAR2(4)   PATH 'bukrs', \" +
    \"            ZEMPID VARCHAR2(20)  PATH 'zempid' \" +
    \"    ) \" +
    \") M \" +
    \"ON (T.BUKRS = M.BUKRS AND T.EMPID = M.ZEMPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        T.PISTAT = DECODE(M.ZRTNCD, 'S', 'S', 'E'), \" +
    \"        T.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        T.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
    \"        T.RTN_CD = M.ZRTNCD, \" +
    \"        T.RTN_MSG = M.ZRTNMG \" +
    \"     WHERE T.PISTAT = 'P'\";


// SH

final string SQL_MERGE_XML_SH = 
    \"MERGE INTO PS_ZZ_EMPL_SAP_IF T \" +
    \"USING ( \" +
    \"    SELECT ZRTNCD, ZRTNMG, BUKRS, ZEMPID \" +
    \"      FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            ZRTNCD VARCHAR2(1)   PATH 'zrtncd', \" +
    \"            ZRTNMG VARCHAR2(20)  PATH 'zrtnmg', \" +
    \"            BUKRS  VARCHAR2(4)   PATH 'bukrs', \" +
    \"            ZEMPID VARCHAR2(20)  PATH 'zempid' \" +
    \"    ) \" +
    \") M \" +
    \"ON (T.BUKRS = M.BUKRS AND T.EMPLID = M.ZEMPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        T.PISTAT = DECODE(M.ZRTNCD, 'S', 'S', 'E'), \" +
    \"        T.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        T.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
    \"        T.RTN_CD = M.ZRTNCD, \" +
    \"        T.RTN_MSG = M.ZRTNMG \" +
    \"     WHERE T.BUKRS = 'S100' AND T.PISTAT = 'P'\";


//## 🔧 겸직정보 MERGE 쿼리

//### HQ - 겸직정보

final string SQL_MERGE_XML_CON_HQ = 
    \"MERGE INTO PS_ZZ_EMPL_CON_SAP_IF T \" +
    \"USING ( \" +
    \"    SELECT ZRTNCD, BUKRS, ZEMPID, ZDEPID \" +
    \"      FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            ZRTNCD VARCHAR2(1)   PATH 'zrtncd', \" +
    \"            BUKRS  VARCHAR2(4)   PATH 'bukrs', \" +
    \"            ZEMPID VARCHAR2(20)  PATH 'zempid', \" +
    \"            ZDEPID VARCHAR2(20)  PATH 'zdepid' \" +
    \"    ) \" +
    \") M \" +
    \"ON (T.BUKRS = M.BUKRS AND T.EMPLID = M.ZEMPID AND T.DEPTID = M.ZDEPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        T.PISTAT = DECODE(M.ZRTNCD, 'S', 'S', 'E'), \" +
    \"        T.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        T.PITIME = TO_CHAR(SYSDATE, 'HH24MISS') \" +
    \"     WHERE T.BUKRS = 'C100' AND T.PISTAT = 'P'\";


//### SH - 겸직정보

final string SQL_MERGE_XML_CON_SH = 
    \"MERGE INTO PS_ZZ_EMPL_CON_SAP_IF T \" +
    \"USING ( \" +
    \"    SELECT ZRTNCD, BUKRS, ZEMPID, ZDEPID \" +
    \"      FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            ZRTNCD VARCHAR2(1)   PATH 'zrtncd', \" +
    \"            BUKRS  VARCHAR2(4)   PATH 'bukrs', \" +
    \"            ZEMPID VARCHAR2(20)  PATH 'zempid', \" +
    \"            ZDEPID VARCHAR2(20)  PATH 'zdepid' \" +
    \"    ) \" +
    \") M \" +
    \"ON (T.BUKRS = M.BUKRS AND T.EMPLID = M.ZEMPID AND T.DEPTID = M.ZDEPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        T.PISTAT = DECODE(M.ZRTNCD, 'S', 'S', 'E'), \" +
    \"        T.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        T.PITIME = TO_CHAR(SYSDATE, 'HH24MISS') \" +
    \"     WHERE T.BUKRS = 'S100' AND T.PISTAT = 'P'\";




//== 임시끝


// 사원코드 ROWNUM 배치 SQL - 10,000건씩

// ==================== 배치 조회 SQL (ROWNUM 제한) ====================

final string SQL_CO_IF060_SEL = 
\"SELECT PISTAT FROM EAI_MAPPING_EMP WHERE BUKRS = ? AND EMPID = ?\";

// HQ - 배치 조회 (10,000건씩)
final string SQL_CO_IF060_HQ_BATCH = 
    \"SELECT * FROM ( \" +
    \"    SELECT BUKRS, EMPLID AS ZEMPID, DISPLAY_NAME AS ZEMPNM, \" +
    \"           DEPTID AS ZDEPID, DEPTNAME AS ZDEPNM, \" +
    \"           IE_CD AS ZPPHCD, ZBANKL AS ZBNKCT, BANK_CD AS ZBNKID, \" +
    \"           ZZ_ACCOUNT_NO AS ZBACNO, EMAIL AS ZEMAIL, \" +
    \"           JOB_POSITION AS ZJOBRK, JOB_TITLE AS ZJOBPS, \" +
    \"           ORG_SUPV_TYPE AS ZSUPTY, EMP_STATUS AS ZEMPST, \" +
    \"           FOSTER_CNT0 AS ZFORE0, FOSTER_CNT1 AS ZFORE1, \" +
    \"           FOSTER_CNT2 AS ZFORE2, FOSTER_CNT3 AS ZFORE3, \" +
    \"           FOSTER_CNT4 AS ZFORE4, FOSTER_CNT5 AS ZFORE5, \" +
    \"           EFFDT AS ZEFFDT, JOB_CD AS ZJOBCD, \" +
    \"           EFF_STATUS AS ZEFFST, STATUS AS ZSTATS, \" +
    \"           NATIONALITY_DIV AS ZFOREI \" +
    \"      FROM PS_ZZ_EMPL_SAP_IF \" +
    \"     WHERE BUKRS = 'C100' \" +
    \"       AND PISTAT = ? \" +
    \"     ORDER BY BUKRS, EMPLID \" +
    \") WHERE ROWNUM <= ?\";

// VJ - 배치 조회
final string SQL_CO_IF060_VJ_BATCH = 
    \"SELECT * FROM ( \" +
    \"    SELECT BUKRS, EMPID AS ZEMPID, ENG_NM AS ZEMPNM, \" +
    \"           DEPT AS ZDEPID, DEPT_NM AS ZDEPNM, \" +
    \"           PPH_FLAG_NM AS ZPPHCD, COUNTRY AS ZBNKCT, \" +
    \"           BANK AS ZBNKID, BANK_ACC_NO AS ZBACNO, \" +
    \"           EMAIL AS ZEMAIL, '' AS ZJOBRK, '' AS ZJOBPS, \" +
    \"           '' AS ZSUPTY, '' AS ZEMPST, '' AS ZFORE0, \" +
    \"           '' AS ZFORE1, '' AS ZFORE2, '' AS ZFORE3, \" +
    \"           '' AS ZFORE4, '' AS ZFORE5, \" +
    \"           TO_CHAR(EFFDT, 'YYYYMMDD') AS ZEFFDT, \" +
    \"           EMP_TYPE AS ZJOBCD, STATUS_CD AS ZEFFST, \" +
    \"           STATUS AS ZSTATS, NATIONALITY_DIV AS ZFOREI \" +
    \"      FROM EAI_MAPPING_EMP \" +
    \"     WHERE PISTAT = ? \" +
    \"     ORDER BY BUKRS, EMPID \" +
    \") WHERE ROWNUM <= ?\";

// JJ - 배치 조회
final string SQL_CO_IF060_JJ_BATCH = 
    \"SELECT * FROM ( \" +
    \"    SELECT CPNY_ID AS BUKRS, PERSON_ID AS ZEMPID, \" +
    \"           ENG_NM AS ZEMPNM, DEPT_NO AS ZDEPID, \" +
    \"           DEPT_NM AS ZDEPNM, IE_CD AS ZPPHCD, \" +
    \"           ZBANKS AS ZBNKCT, BANK_ID AS ZBNKID, \" +
    \"           CARD_NO AS ZBACNO, '' AS ZEMAIL, \" +
    \"           '' AS ZJOBRK, '' AS ZJOBPS, '' AS ZSUPTY, \" +
    \"           '' AS ZEMPST, '' AS ZFORE0, '' AS ZFORE1, \" +
    \"           '' AS ZFORE2, '' AS ZFORE3, '' AS ZFORE4, \" +
    \"           '' AS ZFORE5, \" +
    \"           TO_CHAR(VALID_TO_DATE, 'YYYYMMDD') AS ZEFFDT, \" +
    \"           JOBCODE AS ZJOBCD, STATUS_CD AS ZEFFST, \" +
    \"           STATUS AS ZSTATS, NATIONALITY_DIV AS ZFOREI \" +
    \"      FROM EAI_MAPPING_EMP_DEV \" +
    \"     WHERE PISTAT = ? \" +
    \"     ORDER BY CPNY_ID, PERSON_ID \" +
    \") WHERE ROWNUM <= ?\";

// RJ - 배치 조회
final string SQL_CO_IF060_RJ_BATCH = 
    \"SELECT * FROM ( \" +
    \"    SELECT BUKRS, EMPID AS ZEMPID, ENG_NM AS ZEMPNM, \" +
    \"           DEPT AS ZDEPID, DEPT_NM AS ZDEPNM, \" +
    \"           PPH_FLAG_NM AS ZPPHCD, COUNTRY AS ZBNKCT, \" +
    \"           BANK AS ZBNKID, BANK_ACC_NO AS ZBACNO, \" +
    \"           '' AS ZEMAIL, '' AS ZJOBRK, '' AS ZJOBPS, \" +
    \"           '' AS ZSUPTY, '' AS ZEMPST, '' AS ZFORE0, \" +
    \"           '' AS ZFORE1, '' AS ZFORE2, '' AS ZFORE3, \" +
    \"           '' AS ZFORE4, '' AS ZFORE5, \" +
    \"           TO_CHAR(EFFDT, 'YYYYMMDD') AS ZEFFDT, \" +
    \"           EMP_TYPE AS ZJOBCD, STATUS_CD AS ZEFFST, \" +
    \"           STATUS AS ZSTATS, NATIONALITY_DIV AS ZFOREI \" +
    \"      FROM EAI_MAPPING_EMP \" +
    \"     WHERE PISTAT = ? \" +
    \"     ORDER BY BUKRS, EMPID \" +
    \") WHERE ROWNUM <= ?\";

// QD - 배치 조회
final string SQL_CO_IF060_QD_BATCH = 
    \"SELECT * FROM ( \" +
    \"    SELECT BUKRS, EMPID AS ZEMPID, ENG_NM AS ZEMPNM, \" +
    \"           DEPT AS ZDEPID, DEPT_NM AS ZDEPNM, \" +
    \"           PPH_FLAG_NM AS ZPPHCD, COUNTRY AS ZBNKCT, \" +
    \"           BANK AS ZBNKID, BANK_ACC_NO AS ZBACNO, \" +
    \"           '' AS ZEMAIL, '' AS ZJOBRK, '' AS ZJOBPS, \" +
    \"           '' AS ZSUPTY, '' AS ZEMPST, '' AS ZFORE0, \" +
    \"           '' AS ZFORE1, '' AS ZFORE2, '' AS ZFORE3, \" +
    \"           '' AS ZFORE4, '' AS ZFORE5, \" +
    \"           TO_CHAR(EFFDT, 'YYYYMMDD') AS ZEFFDT, \" +
    \"           EMP_TYPE AS ZJOBCD, STATUS_CD AS ZEFFST, \" +
    \"           STATUS AS ZSTATS, NATIONALITY_DIV AS ZFOREI \" +
    \"      FROM EAI_MAPPING_EMP \" +
    \"     WHERE PISTAT = ? \" +
    \"     ORDER BY BUKRS, EMPID \" +
    \") WHERE ROWNUM <= ?\";

// SH - 배치 조회
final string SQL_CO_IF060_SH_BATCH = 
    \"SELECT * FROM ( \" +
    \"    SELECT BUKRS, EMPLID AS ZEMPID, DISPLAY_NAME AS ZEMPNM, \" +
    \"           DEPTID AS ZDEPID, DEPTNAME AS ZDEPNM, \" +
    \"           IE_CD AS ZPPHCD, ZBANKL AS ZBNKCT, BANK_CD AS ZBNKID, \" +
    \"           ZZ_ACCOUNT_NO AS ZBACNO, EMAIL AS ZEMAIL, \" +
    \"           JOB_POSITION AS ZJOBRK, JOB_TITLE AS ZJOBPS, \" +
    \"           ORG_SUPV_TYPE AS ZSUPTY, EMP_STATUS AS ZEMPST, \" +
    \"           FOSTER_CNT0 AS ZFORE0, FOSTER_CNT1 AS ZFORE1, \" +
    \"           FOSTER_CNT2 AS ZFORE2, FOSTER_CNT3 AS ZFORE3, \" +
    \"           FOSTER_CNT4 AS ZFORE4, FOSTER_CNT5 AS ZFORE5, \" +
    \"           EFFDT AS ZEFFDT, JOB_CD AS ZJOBCD, \" +
    \"           EFF_STATUS AS ZEFFST, STATUS AS ZSTATS, \" +
    \"           NATIONALITY_DIV AS ZFOREI \" +
    \"      FROM PS_ZZ_EMPL_SAP_IF \" +
    \"     WHERE BUKRS = 'S100' \" +
    \"       AND PISTAT = ? \" +
    \"     ORDER BY BUKRS, EMPLID \" +
    \") WHERE ROWNUM <= ?\";

    
// ==================== PISTAT R→P 업데이트 SQL (범위 조건) ====================

// HQ - R→P 업데이트 (기본정보)
final string SQL_UPDATE_PISTAT_HQ = 
    \"UPDATE PS_ZZ_EMPL_SAP_IF \" +
    \"   SET PISTAT = ?, \" +
    \"       PIDATE = ?, \" +
    \"       PITIME = ? \" +
    \" WHERE BUKRS = 'C100' \" +
    \"   AND PISTAT = 'R' \" +
    \"   AND EMPLID >= ? \" +
    \"   AND EMPLID <= ?\";

// SH - R→P 업데이트 (기본정보)
final string SQL_UPDATE_PISTAT_SH = 
    \"UPDATE PS_ZZ_EMPL_SAP_IF \" +
    \"   SET PISTAT = ?, \" +
    \"       PIDATE = ?, \" +
    \"       PITIME = ? \" +
    \" WHERE BUKRS = 'S100' \" +
    \"   AND PISTAT = 'R' \" +
    \"   AND EMPLID >= ? \" +
    \"   AND EMPLID <= ?\";

// ==================== 겸직정보 R→P 업데이트 SQL (범위 조건) ====================

// HQ - R→P 업데이트 (겸직정보)
final string SQL_UPDATE_PISTAT_CON_HQ = 
    \"UPDATE PS_ZZ_EMPL_CON_SAP_IF \" +
    \"   SET PISTAT = ?, \" +
    \"       PIDATE = ?, \" +
    \"       PITIME = ? \" +
    \" WHERE BUKRS = 'C100' \" +
    \"   AND PISTAT = 'R' \" +
    \"   AND EMPLID >= ? \" +
    \"   AND EMPLID <= ?\";

// SH - R→P 업데이트 (겸직정보)
final string SQL_UPDATE_PISTAT_CON_SH = 
    \"UPDATE PS_ZZ_EMPL_CON_SAP_IF \" +
    \"   SET PISTAT = ?, \" +
    \"       PIDATE = ?, \" +
    \"       PITIME = ? \" +
    \" WHERE BUKRS = 'S100' \" +
    \"   AND PISTAT = 'R' \" +
    \"   AND EMPLID >= ? \" +
    \"   AND EMPLID <= ?\";

// ==================== 겸직정보 조회 SQL (범위 조건, PISTAT='P') ====================

// HQ - 겸직정보 조회 (범위 조건)
final string SQL_SELECT_CON_HQ = 
    \"SELECT BUKRS, EMPLID AS ZEMPID, DEPTID AS ZDEPID \" +
    \"  FROM PS_ZZ_EMPL_CON_SAP_IF \" +
    \" WHERE BUKRS = 'C100' \" +
    \"   AND PISTAT = ? \" +
    \"   AND EMPLID >= ? \" +
    \"   AND EMPLID <= ? \" +
    \" ORDER BY EMPLID\";

// SH - 겸직정보 조회 (범위 조건)
final string SQL_SELECT_CON_SH = 
    \"SELECT BUKRS, EMPLID AS ZEMPID, DEPTID AS ZDEPID \" +
    \"  FROM PS_ZZ_EMPL_CON_SAP_IF \" +
    \" WHERE BUKRS = 'S100' \" +
    \"   AND PISTAT = ? \" +
    \"   AND EMPLID >= ? \" +
    \"   AND EMPLID <= ? \" +
    \" ORDER BY EMPLID\";   
      

// -- ============================================================================
// -- 부서코드(DeptMaster) XMLTABLE Bulk UPDATE SQL - 최종본
// -- ============================================================================
// -- 수정사항:
// -- 1. HQ: WHERE BUKRS = 'C100' 조건 추가
// -- 2. SH: WHERE BUKRS = 'S100' 조건 추가  
// -- 3. PISTAT: DECODE(M.ZRTNCD, 'S', 'S', 'R') 방식 사용
// -- 4. PIDATE, PITIME: TO_CHAR(SYSDATE, ...) 방식 사용
// -- 5. PICODE = 'COIF020' 추가
// -- ============================================================================

// HQ용 SQL
final string SQL_CO_IF010_HQ_RESULT_XML = 
    \"MERGE INTO PS_ZZ_ORG_SAP_IF t \" +
    \"USING ( \" +
    \"    SELECT \" +
    \"        x.zrtncd, \" +
    \"        x.zrtnmg, \" +
    \"        x.bukrs, \" +
    \"        x.zdepid \" +
    \"    FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            zrtncd  VARCHAR2(2)   PATH 'zrtncd', \" +
    \"            zrtnmg  VARCHAR2(500) PATH 'zrtnmg', \" +
    \"            bukrs   VARCHAR2(4)   PATH 'bukrs', \" +
    \"            zdepid  VARCHAR2(20)  PATH 'zdepid' \" +
    \"    ) x \" +
    \") s \" +
    \"ON (t.BUKRS = s.bukrs AND t.DEPTID = s.zdepid) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        t.PISTAT = DECODE(s.zrtncd, 'S', 'S', 'R'), \" +
    \"        t.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        t.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
    \"        t.PICODE = 'COIF020', \" +
    \"        t.RTN_CD = s.zrtncd, \" +
    \"        t.RTN_MSG = s.zrtnmg \" +
    \" WHERE t.BUKRS = 'C100' AND  T.PISTAT = 'P'\";

// VJ용 SQL
final string SQL_CO_IF010_VJ_RESULT_XML = 
\"MERGE INTO HUBICVJ.EAI_MAPPING_DEPT T \" +
\"USING ( \" +
\"    SELECT x.zrtncd, x.bukrs, x.zdepid \" +
\"    FROM XMLTABLE( \" +
\"        '/items/r' \" +
\"        PASSING XMLTYPE(?) \" +
\"        COLUMNS \" +
\"            zrtncd VARCHAR2(2 CHAR)  PATH 'zrtncd', \" +
\"            bukrs  VARCHAR2(4 CHAR)  PATH 'bukrs', \" +
\"            zdepid VARCHAR2(20 CHAR) PATH 'zdepid' \" +
\"    ) x\" +
\") M \" +
\"ON (T.bukrs = M.bukrs AND T.dept = M.zdepid) \" +
\"WHEN MATCHED THEN \" +
\"UPDATE SET \" +
\"    T.PISTAT = DECODE(M.zrtncd, 'S', 'S', 'R'), \" +
\"    T.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
\"    T.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
\"    T.RTN_CD = M.zrtncd \" +
\"WHERE T.PISTAT = 'P'\";




// JJ용 SQL

final string SQL_CO_IF010_JJ_RESULT_XML = 
    \"MERGE INTO EAI_MAPPING_DEPT_DEV T \" +
    \"USING ( \" +
    \"    SELECT ZRTNCD, ZRTNMG, BUKRS, ZDEPID \" +
    \"      FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            ZRTNCD VARCHAR2(1)   PATH 'zrtncd', \" +
    \"            ZRTNMG VARCHAR2(20)  PATH 'zrtnmg', \" +
    \"            BUKRS  VARCHAR2(4)   PATH 'bukrs', \" +
    \"            ZDEPID VARCHAR2(20)  PATH 'zdepid' \" +
    \"    ) \" +
    \") M \" +
    \"ON (T.CPNY_ID = M.BUKRS AND T.DEPT_NO = M.ZDEPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        T.PISTAT = DECODE(M.ZRTNCD, 'S', 'S', 'R'), \" +
    \"        T.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        T.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
    \"        T.RTN_CD = M.ZRTNCD, \" +
    \"        T.RTN_MSG = M.ZRTNMG \" +
    \"     WHERE T.PISTAT = 'P'\";


// RJ용 SQL (JJ와 동일한 테이블 구조)
final string SQL_CO_IF010_RJ_RESULT_XML = 
    \"MERGE INTO EAI_MAPPING_DEPT_DEV t \" +
    \"USING ( \" +
    \"    SELECT \" +
    \"        x.zrtncd, \" +
    \"        x.zrtnmg, \" +
    \"        x.bukrs, \" +
    \"        x.zdepid \" +
    \"    FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            zrtncd  VARCHAR2(2)   PATH 'zrtncd', \" +
    \"            zrtnmg  VARCHAR2(20) PATH 'zrtnmg', \" +
    \"            bukrs   VARCHAR2(4)   PATH 'bukrs', \" +
    \"            zdepid  VARCHAR2(20)  PATH 'zdepid' \" +
    \"    ) x \" +
    \") s \" +
    \"ON (t.CPNY_ID = s.bukrs AND t.DEPT_NO = s.zdepid) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        t.PISTAT = DECODE(s.zrtncd, 'S', 'S', 'R'), \" +
    \"        t.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        t.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
    \"        t.PICODE = 'COIF020', \" +
    \"        t.RTN_CD = s.zrtncd, \" +
    \"        t.RTN_MSG = s.zrtnmg \" +
    \"        WHERE t.PISTAT = 'P' \";

// QD용 SQL
final string SQL_CO_IF010_QD_RESULT_XML = 
    \"MERGE INTO EAI_MAPPING_DEPT t \" +
    \"USING ( \" +
    \"    SELECT \" +
    \"        x.zrtncd, \" +
    \"        x.zrtnmg, \" +
    \"        x.bukrs, \" +
    \"        x.zdepid \" +
    \"    FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            zrtncd  VARCHAR2(2)   PATH 'zrtncd', \" +
    \"            zrtnmg  VARCHAR2(20) PATH 'zrtnmg', \" +
    \"            bukrs   VARCHAR2(4)   PATH 'bukrs', \" +
    \"            zdepid  VARCHAR2(20)  PATH 'zdepid' \" +
    \"    ) x \" +
    \") s \" +
    \"ON (t.BUKRS = s.bukrs AND t.DEPT = s.zdepid) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        t.PISTAT = DECODE(s.zrtncd, 'S', 'S', 'R'), \" +
    \"        t.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        t.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
    \"        t.PICODE = 'COIF020', \" +
    \"        t.RTN_CD = s.zrtncd, \" +
    \"        t.RTN_MSG = s.zrtnmg\" +
     \"       WHERE T.PISTAT = 'P' \"; 

// SH용 SQL
final string SQL_CO_IF010_SH_RESULT_XML = 
    \"MERGE INTO PS_ZZ_ORG_SAP_IF t \" +
    \"USING ( \" +
    \"    SELECT \" +
    \"        x.zrtncd, \" +
    \"        x.zrtnmg, \" +
    \"        x.bukrs, \" +
    \"        x.zdepid \" +
    \"    FROM XMLTABLE( \" +
    \"        '/items/r' \" +
    \"        PASSING XMLTYPE(?) \" +
    \"        COLUMNS \" +
    \"            zrtncd  VARCHAR2(2)   PATH 'zrtncd', \" +
    \"            zrtnmg  VARCHAR2(20) PATH 'zrtnmg', \" +
    \"            bukrs   VARCHAR2(4)   PATH 'bukrs', \" +
    \"            zdepid  VARCHAR2(20)  PATH 'zdepid' \" +
    \"    ) x \" +
    \") s \" +
    \"ON (t.BUKRS = s.bukrs AND t.DEPTID = s.zdepid) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET \" +
    \"        t.PISTAT = DECODE(s.zrtncd, 'S', 'S', 'R'), \" +
    \"        t.PIDATE = TO_CHAR(SYSDATE, 'YYYYMMDD'), \" +
    \"        t.PITIME = TO_CHAR(SYSDATE, 'HH24MISS'), \" +
    \"        t.PICODE = 'COIF020', \" +
    \"        t.RTN_CD = s.zrtncd, \" +
    \"        t.RTN_MSG = s.zrtnmg \" +
    \" WHERE t.BUKRS = 'S100' AND T.PISTAT = 'P' \";
    
// 사원코드 ROWNUM 배치 SQL - 10,000건씩
            
// ==================== R→P UPDATE SQL (서브쿼리 + ROWNUM) ====================

// VJ 
final string SQL_UPDATE_SUB_VJ = 
    \"MERGE INTO EAI_MAPPING_EMP t \" +
    \"USING ( \" +
    \"    SELECT BUKRS, EMPID FROM ( \" +
    \"        SELECT BUKRS, EMPID \" +
    \"          FROM EAI_MAPPING_EMP \" +
    \"         WHERE PISTAT = ? \" +
    \"         ORDER BY BUKRS, EMPID \" +
    \"    ) WHERE ROWNUM <= ? \" +
    \") s \" +
    \"ON (t.BUKRS = s.BUKRS AND t.EMPID = s.EMPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET PISTAT = ?, PIDATE = ?, PITIME = ?\";

// JJ 
final string SQL_UPDATE_SUB_JJ = 
    \"MERGE INTO EAI_MAPPING_EMP_DEV t \" +
    \"USING ( \" +
    \"    SELECT CPNY_ID, PERSON_ID FROM ( \" +
    \"        SELECT CPNY_ID, PERSON_ID \" +
    \"          FROM EAI_MAPPING_EMP_DEV \" +
    \"         WHERE PISTAT = ? \" +
    \"         ORDER BY CPNY_ID, PERSON_ID \" +
    \"    ) WHERE ROWNUM <= ? \" +
    \") s \" +
    \"ON (t.CPNY_ID = s.CPNY_ID AND t.PERSON_ID = s.PERSON_ID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET PISTAT = ?, PIDATE = ?, PITIME = ?\";

// RJ 
final string SQL_UPDATE_SUB_RJ = 
    \"MERGE INTO EAI_MAPPING_EMP t \" +
    \"USING ( \" +
    \"    SELECT BUKRS, EMPID FROM ( \" +
    \"        SELECT BUKRS, EMPID \" +
    \"          FROM EAI_MAPPING_EMP \" +
    \"         WHERE PISTAT = ? \" +
    \"         ORDER BY BUKRS, EMPID \" +
    \"    ) WHERE ROWNUM <= ? \" +
    \") s \" +
    \"ON (t.BUKRS = s.BUKRS AND t.EMPID = s.EMPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET PISTAT = ?, PIDATE = ?, PITIME = ?\";

// QD 
final string SQL_UPDATE_SUB_QD = 
    \"MERGE INTO EAI_MAPPING_EMP t \" +
    \"USING ( \" +
    \"    SELECT BUKRS, EMPID FROM ( \" +
    \"        SELECT BUKRS, EMPID \" +
    \"          FROM EAI_MAPPING_EMP \" +
    \"         WHERE PISTAT = ? \" +
    \"         ORDER BY BUKRS, EMPID \" +
    \"    ) WHERE ROWNUM <= ? \" +
    \") s \" +
    \"ON (t.BUKRS = s.BUKRS AND t.EMPID = s.EMPID) \" +
    \"WHEN MATCHED THEN \" +
    \"    UPDATE SET PISTAT = ?, PIDATE = ?, PITIME = ?\";
",
    "$Type": "dr.APLProfileData",
    "$Version": 1.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\Projects\\PUSAN\\00.이관작업\\22_Q_1210\\20261210_22Q_Export.zip"
}
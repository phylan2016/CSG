{
  "Key": "DR1755751985649",
  "Name": "APL_SQL_Functions",
  "Type": "APL Code",
  "Version": 3,
  "Folder": "ModuleFI_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "Definition": "
// 급여 정보 
final string SQL_FI00230_SEL = 
    \"SELECT BUKRS as Bukrs,    GSBER as Gsber, GJAHR as Gjahr,  MONTH as Month,   CLOSING_STATUS as ClosingStatus, \" +
    \"       RUN_TYPE as RunType, SUB_RUN_TYPE as SubRunType, SEQ as Seq,   ERD_CD as ErdCd, DEPT_NO as DeptNo, WORK_DIV as WorkDiv, \" +
    \"       WAERS as Waers,    HRBTR as Hrbtr, TO_CHAR(BELNR) as Belnr, LABOR_TP as LaborTp \" +
    \"  FROM PS_ZZ_PAYROLL_ERP_IF  \" +
    \" WHERE BUKRS = ? \" +
    \"   AND GSBER LIKE NVL(?, '%') \" +
    \"   AND GJAHR = ? \" +
    \"   AND MONTH = ? \" +
    \"   AND CLOSING_STATUS = ? \" +
    \"   AND RUN_TYPE = ? \" +
\t\"   AND SUB_RUN_TYPE  = ? \";  

// 급여 전표 생성
final string SQL_FI00260_UPDATE = 
    \"UPDATE PS_ZZ_NCFSAL_ERP_IF \" +
    \"   SET BELNR = ? \" +
    \"WHERE BUKRS = ? \" +
    \"  AND GSBER LIKE NVL(?, '%') \" +
    \"  AND GJAHR = ? \" +
    \"  AND MONTH = ? \" +
    \"  AND CLOSING_STATUS = ? \" +
    \"  AND RUN_TYPE  = ?  \" + 
\t\"  AND SUB_RUN_TYPE  = ? \" +
    \"   AND SEQ = ? \" ;
    
// Python 용 SQL
final string SQL_FI00260_PYM= 
\"\"\"
    UPDATE PS_ZZ_PAYROLL_ERP_IF 
       SET BELNR = :1, 
           PICODE = :2,
           PISTAT = :3,
           PIDATE = :4,
           PITIME = :5 
    WHERE BUKRS = :6 
      AND GSBER LIKE NVL(:7, '%') 
      AND GJAHR = :8 
      AND MONTH = :9 
      AND CLOSING_STATUS = :10 
      AND RUN_TYPE  = :11 
\t  AND SUB_RUN_TYPE  = :12 
      AND SEQ = :13 
\"\"\" ;




",
    "$Type": "dr.APLProfileData",
    "$Version": 1.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from C:\\zz_Install\\Source\\ModuleFA_FI00260_Modify_20261106.zip"
}
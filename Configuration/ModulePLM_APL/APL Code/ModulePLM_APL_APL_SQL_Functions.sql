{
  "Key": "DR1776992537254",
  "Name": "APL_SQL_Functions",
  "Type": "APL Code",
  "Version": 4,
  "Folder": "ModulePLM_APL",
  "Owner": "mzadmin",
  "Is Valid": true,
  "Access Groups -read -write -execute": [
    "Administrator",
    "Administrator",
    "Administrator"
  ],
  "Data": {
    "Definition": "// PLM-IF002 PLM Resource Plan Receive
final string SQL_APSIF0045_LOCK = 
    \"UPDATE csg.dro_plm_rp_result \" + 
    \"   SET pistat = 'P' \"+
    \" WHERE pistat = 'R' \";
    
final string SQL_APSIF0045_GET = 
    \"SELECT apsid, werks, operation_code, sub_operation_code, building, \"+
    \"       arbpl, line_tplnr, line, machine_prt, from_date, to_date, \"+
    \"       company, resource_type, over_short_type, retain_qty, actual_qty, \"+
    \"       required_qty,standard_daily_capa, required_daily_capa, caoa_adjust, \"+
    \"       required_qty,standard_daily_capa, required_daily_capa, caoa_adjust, \"+
    \"       count(*) over() AS tot_cnt \"+
    \"  FROM csg.dro_plm_rp_result \"+
    \" WHERE pistat = %s \"+
    \"ORDER BY apsid, werks, operation_code, sub_operation_code, building, arbpl, line, machine_prt, from_date \"+
    \"LIMIT %s \"+
    \"OFFSET %s \";

final string SQL_APSIF0045_SET = 
    \"UPDATE csg.dro_plm_rp_result AS r\" + 
    \"   SET picode = t.picode, pistat = t.pistat, pidate = t.pidate, pitime = t.pitime \"+
    \"  FROM (VALUES %s) AS t( \" +
    \"        picode, pistat, pidate, pitime, apsid, werks, operation_code, \"+
    \"        sub_operation_code, building, arbpl, line, machine_prt, from_date ) \" +
    \" WHERE r.apsid = t.apsid AND r.werks = t.werks AND r.operation_code = t.operation_code \"+
    \"   AND r.sub_operation_code = t.sub_operation_code AND r.building = t.building AND r.arbpl = t.arbpl \"+
    \"   AND r.line = t.line AND r.machine_prt = t.machine_prt AND r.from_date = t.from_date \";


final string SQL_PLMIF0003_HEAD_UPSERT = 
\"INSERT INTO csg.dri_plm_res_dispatch_plan_header \" +
\"       ( plnum, plant, tplnr, actcd, factory, building, line, arbpl, due_dat, ie_num,  \" +
\"         req_dat, req_usr, status, remarks, picode, pistat, pidate, pitime ) \" +
\"VALUES %s \"+
\"ON CONFLICT (plnum) \" +
\"DO UPDATE SET \" +
\" plant         = EXCLUDED.plant        , \" +
\" tplnr         = EXCLUDED.tplnr        , \" +
\" actcd         = EXCLUDED.actcd        , \" +
\" factory       = EXCLUDED.factory      , \" +
\" building      = EXCLUDED.building     , \" +
\" line          = EXCLUDED.line         , \" +
\" arbpl         = EXCLUDED.arbpl        , \" +
\" due_dat       = EXCLUDED.due_dat      , \" +
\" ie_num        = EXCLUDED.ie_num       , \" +
\" req_dat       = EXCLUDED.req_dat      , \" +
\" req_usr       = EXCLUDED.req_usr      , \" +
\" status        = EXCLUDED.status       , \" +
\" remarks       = EXCLUDED.remarks      , \" +
\" picode        = EXCLUDED.picode       , \" +
\" pistat        = EXCLUDED.pistat       , \" +
\" pidate        = EXCLUDED.pidate       , \" +
\" pitime        = EXCLUDED.pitime         \";



final string SQL_PLMIF0003_ITEM_UPSERT = 
\"INSERT INTO csg.dri_plm_res_dispatch_plan_item \" +
\"       ( plnum, item_num, tplnr, chgty, tplma, zz_mainprc, zz_process, zz_ppmac, status, remarks ) \" +
\"VALUES %s \"+
\"ON CONFLICT (plnum, item_num) \" +
\"DO UPDATE SET \" +
\" tplnr         = EXCLUDED.tplnr        , \" +
\" chgty         = EXCLUDED.chgty        , \" +
\" tplma         = EXCLUDED.tplma        , \" +
\" zz_mainprc    = EXCLUDED.zz_mainprc   , \" +
\" zz_process    = EXCLUDED.zz_process   , \" +
\" zz_ppmac      = EXCLUDED.zz_ppmac     , \" +
\" status        = EXCLUDED.status       , \" +
\" remarks       = EXCLUDED.remarks        \";


final string SQL_PLMIF0003_EQPT_UPSERT = 
\"INSERT INTO csg.dri_plm_res_dispatch_plan_equipment \" +
\"       ( plnum, item_num, tplnr, equnr, chgty, due_dat, status, remarks, submt )  \" +
\"VALUES %s \"+
\"ON CONFLICT (plnum, item_num) \" +
\"DO UPDATE SET \" +
\" item_num  = EXCLUDED.item_num     , \" +
\" tplnr     = EXCLUDED.tplnr        , \" +
\" equnr     = EXCLUDED.equnr        , \" +
\" chgty     = EXCLUDED.chgty        , \" +
\" due_dat   = EXCLUDED.due_dat      , \" +
\" status    = EXCLUDED.status       , \" +
\" remarks   = EXCLUDED.remarks      , \" +
\" submt     = EXCLUDED.submt          \";


final string SQL_PLMIF0003_LINE_UPSERT = 
\"INSERT INTO csg.dri_plm_res_dispatch_plan_line \" +
\"       ( plnum, item_num, submt, tplnr, quantity, due_dat, status, remarks ) \" +
\"VALUES %s \"+
\"ON CONFLICT (plnum, item_num) \" +
\"DO UPDATE SET \" +
\" submt         = EXCLUDED.submt        , \" +
\" tplnr         = EXCLUDED.tplnr        , \" +
\" quantity      = EXCLUDED.quantity     , \" +
\" due_dat       = EXCLUDED.due_dat      , \" +
\" status        = EXCLUDED.status       , \" +
\" remarks       = EXCLUDED.remarks        \";
",
    "$Type": "dr.APLProfileData",
    "$Version": 1.0
  },
  "documentation": "",
  "Is Dry Run": false,
  "$Type": "dr.Configuration",
  "$Version": 10.1,
  "Comment": "Imported from D:\\temp\\a.zip"
}
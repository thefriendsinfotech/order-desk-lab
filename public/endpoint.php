<?php
declare(strict_types=1);
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');
header("Content-Security-Policy: default-src 'self'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'");
session_start(['cookie_httponly'=>true,'cookie_samesite'=>'Strict','cookie_secure'=>isset($_SERVER['HTTPS']),'use_strict_mode'=>true]);
$root=dirname(__DIR__);
$catalog=json_decode(file_get_contents("$root/catalog.json"),true);
$db=new PDO("sqlite:$root/desk.sqlite",null,null,[PDO::ATTR_ERRMODE=>PDO::ERRMODE_EXCEPTION]);
$db->exec('PRAGMA busy_timeout=4000; CREATE TABLE IF NOT EXISTS jobs(id TEXT PRIMARY KEY,shop TEXT,created TEXT,detail TEXT,amount INTEGER,stage TEXT,cabin INTEGER,start TEXT,finish TEXT)');
function check($cond,$code=422){if(!$cond){http_response_code($code);exit("Request not accepted ($code)");}}
function esc($v){return htmlspecialchars((string)$v,ENT_QUOTES,'UTF-8');}
$_SESSION['token']??=bin2hex(random_bytes(24));$csrf=$_SESSION['token'];
if($_SERVER['REQUEST_METHOD']==='POST'){
 check((int)($_SERVER['CONTENT_LENGTH']??0)<20000,413);
 if(($_SERVER['CONTENT_TYPE']??'')==='application/json'){
  check(($_SERVER['HTTP_X_STUDIO']??'')==='demo' && ($_SERVER['HTTP_SEC_FETCH_SITE']??'same-origin')==='same-origin',403);
  $d=json_decode(file_get_contents('php://input'),true);$shop=$d['shop']??null;
  check(is_string($shop)&&isset($catalog[$shop]));$items=$catalog[$shop];$n=(int)substr($shop,0,2);
  $detail=[];$amount=0;$c=$a=$b=null;
  $db->exec('BEGIN IMMEDIATE');
  if($n===10){
   $c=$d['i']??null;$a=$d['arrival']??'';$b=$d['departure']??'';$g=$d['guests']??null;
   check(is_int($c)&&isset($items[$c])&&is_int($g)&&$g>0&&$g<=$items[$c][1]);
   foreach([$a,$b] as $v)check(is_string($v)&&preg_match('/^\d{4}-\d{2}-\d{2}$/D',$v)&&gmdate('Y-m-d',strtotime($v.' UTC')?:0)===$v);
   $days=(strtotime($b.' UTC')-strtotime($a.' UTC'))/86400;check($days>=1&&$days<=30&&$a>=gmdate('Y-m-d'));
   $q=$db->prepare("SELECT 1 FROM jobs WHERE cabin=? AND start<? AND finish>? AND stage!='Cancelled'");$q->execute([$c,$b,$a]);check(!$q->fetchColumn(),409);
   $amount=$days*$items[$c][2];$detail[]=$items[$c][0]." · $g guests · $a to $b";
   $extras=$d['extras']??[];check(is_array($extras)&&count($extras)<=4);$seen=[];
   foreach($extras as $j){check(is_int($j)&&$j>=0&&$j<4&&!isset($seen[$j]));$seen[$j]=1;$amount+=[28,12,60,35][$j];$detail[]=['Breakfast','Firewood','Hot tub','Bikes'][$j];}
  }else{
   $ship=$d['ship']??null;check(in_array($ship,[0,1],true));$lines=$d['lines']??[];check(is_array($lines)&&count($lines)>0&&count($lines)<=175);
   foreach($lines as $line){
    $i=$line['i']??null;$q=$line['q']??null;$v=$line['v']??null;
    check(is_int($i)&&isset($items[$i])&&is_int($q)&&$q>0&&$q<=99&&is_int($v)&&isset($items[$i][2][$v]));
    $detail[]=$q.' × '.$items[$i][0].' '.$items[$i][2][$v];$amount+=$items[$i][1]*$q;
   }
   $amount+=$ship*($n===22?0:($n>=19?5:15));$detail[]=($n===22?['Dine in','Takeaway']:($n>=19?['Pickup','Local delivery']:['Standard','Express']))[$ship];
  }
  $id=bin2hex(random_bytes(8));$db->prepare('INSERT INTO jobs VALUES(?,?,?,?,?,?,?,?,?)')->execute([$id,$shop,gmdate('Y-m-d H:i'),implode(' · ',$detail),$amount,'Received',$c,$a,$b]);$db->exec('COMMIT');
  header('Content-Type: application/json');echo json_encode(['ref'=>$id,'total'=>$amount]);exit;
 }
 check(hash_equals($csrf,$_POST['token']??''),403);
 if(isset($_POST['password'])){
  $hash=getenv('STUDIO_HASH');check($hash&&password_verify($_POST['password'],$hash),403);session_regenerate_id(true);$_SESSION['auth']=time();unset($_SESSION['token']);
 }elseif(isset($_POST['logout'])){$_SESSION=[];session_destroy();}
 else{
  check(($_SESSION['auth']??0)>time()-1800,403);check(in_array($_POST['stage']??'', ['Received','Preparing','Complete','Cancelled'],true));
  $db->prepare("UPDATE jobs SET stage=? WHERE id=? AND stage!='Cancelled'")->execute([$_POST['stage'],$_POST['id']]);
 }
 header('Location: endpoint.php',true,303);exit;
}
function token(){global $csrf;echo '<input type=hidden name=token value="'.$csrf.'">';}
?><!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Studio orders</title>
<style>body{font:16px/1.5 system-ui;color:#193432;background:#edf2ef;margin:6vw auto;padding:0 5vw;max-width:1000px}article,form{background:white;border-radius:16px;padding:16px;margin:10px 0}input,select,button{padding:12px;border:1px solid #abc;border-radius:8px;max-width:95%}button{background:#124b44;color:white}small{color:#49686a}article form{padding:0}b{float:right}</style>
<small>FRIENDS INFOTECH / TEST DATA ONLY</small><h1>Order desk</h1>
<?php if(($_SESSION['auth']??0)<=time()-1800){?><form method=post><?php token();?><label>Administrator password <input type=password name=password required></label> <button>Sign in</button></form><?php exit;}?>
<form method=post><?php token();?><button name=logout>Sign out</button> · Last 100 demo orders · UTC</form>
<?php foreach($db->query('SELECT * FROM jobs ORDER BY rowid DESC LIMIT 100') as $r){?>
<article><b>$<?=esc($r['amount'])?></b><strong><?=esc($r['shop'])?></strong><br><small><?=esc($r['created'].' / '.$r['id'])?></small><p><?=esc($r['detail'])?></p>
<form method=post><?php token();?><input type=hidden name=id value="<?=esc($r['id'])?>"><select name=stage aria-label="Status"><?php foreach(['Received','Preparing','Complete','Cancelled'] as $s)echo '<option '.($r['stage']===$s?'selected':'').'>'.$s.'</option>';?></select> <button>Update</button></form></article><?php } ?>

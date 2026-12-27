<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
	<title>Kefka's Discworld MUD Maps</title>
	<link rel="stylesheet" type="text/css" href="MainStyle.css" />
	<meta http-equiv="Content-Type" content="text/html; charset=iso-8859-1" />
	<meta name="author" content="Kefka" />
	<meta name="keywords" content="Discworld MUD maps airk Pratchett grid overlay" />
	<meta name="description" content="A page where you can add a grid overlay to Kefka's Discworld MUD maps." />
	<link rel="shortcut icon" href="favicon.ico" />
	<style type="text/css">
	td {border: 1px solid #C00000; color: #C00000; font: normal bold 14px "Arial",sans-serif; text-align: left; vertical-align: top; padding: 5px;}
	</style>
</head>

 <body>
	<div align="center">
		<a href="index.html">
			<img src="logo.png" height="103" width="387" alt="Kefka's Discworld MUD Maps" title="Kefka's Discworld MUD Maps" />
		</a>

	<br /><br /><br />

<div class="idea_content" style="border-bottom: solid #073DFE 2px;">
		<h1>Map Grid Overlay</h1>
		<p>Use this page to add a grid overlay to my maps.</p>

  <form name="gen" method="get" action="grid.php">

	<p><strong>Grid Size:</strong>
	<input type="radio" name="size" id="1" value="100"  /><label for="1"> Small (100px)</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="size" id="2" value="200" checked="checked" /><label for="2"> Large (200px)</label></p>

	<p><strong>Map:</strong>
	<input type="radio" name="map" id="3" value="Ankh-Morpork" checked="checked" /><label for="3"> Ankh-Morpork</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="4" value="Bes_Pelargic"  /><label for="4"> Bes Pelargic</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="5" value="Djelibeybi"  /><label for="5"> Djelibeybi</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="6" value="Ramtops"  /><label for="6"> Ramtops</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="7" value="Genua"  /><label for="7"> Genua</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="8" value="Sto_Lat"  /><label for="8"> Sto Lat</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</p>
	<p><input type="submit" value="Submit" /></p>
  </form>
</div>
<div align="left">
</div></div>
<div style="font-size: 11px; text-align: center; font-style: italic; padding-top: 20px;">Back to <a href="index.html">map page</a>.</div>
 </body>
</html>
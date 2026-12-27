<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
	<title>Kefka's Discworld MUD Maps</title>
	<link rel="stylesheet" type="text/css" href="MainStyle.css" />
	<meta http-equiv="Content-Type" content="text/html; charset=iso-8859-1" />
	<meta name="author" content="Kefka" />
	<meta name="keywords" content="Discworld MUD maps airk Pratchett search text" />
	<meta name="description" content="A page where you can create more accessible versions of Kefka's Discworld MUD maps." />
	<link rel="shortcut icon" href="favicon.ico" />
</head>

 <body onload="document.gen.text.focus();">
	<div align="center">
		<a href="index.html">
			<img src="logo.png" height="103" width="387" alt="Kefka's Discworld MUD Maps" title="Kefka's Discworld MUD Maps" />
		</a>

	<br /><br /><br />

<div class="idea_content" style="border-bottom: solid #073DFE 2px;">
		<h1>Map Accessibility Enhancer</h1>
		<p>Use this page to create more accessible versions of my maps.  This will tweak some colours and add letters to identify a few building/shop types.  If you have suggests for further tweaks, please let me know.<br />It's quite resource intensive and <strong>may take up to 10 seconds to complete</strong>, so please save a local copy for re-use.<br />An up-to-date accessible copy of a map will be used if it already exists - Thanks to Siilaan for the suggestion!</p>

  <form name="gen" method="get" action="access.php" onsubmit="document.getElementById('generating').style.display = 'block';">


	<p style="text-align: center;">
	<input type="radio" name="map" id="3" value="Ankh-Morpork" checked="checked" /><label for="3"> Ankh-Morpork</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="4" value="Bes_Pelargic"  /><label for="4"> Bes Pelargic</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="5" value="Djelibeybi"  /><label for="5"> Djelibeybi</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="6" value="Ramtops"  /><label for="6"> Ramtops</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="7" value="Genua"  /><label for="7"> Genua</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="8" value="Sto_Lat"  /><label for="8"> Sto Lat</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="9" value="Uberwald"  /><label for="9"> Uberwald</label></p>

	<p style="text-align: center;"><input type="submit" value="Submit" /></p>
  </form>
</div>
<div name="generating" id="generating" style="display: none; text-align: center; color: #FF6600; font-weight: bold; padding-top: 20px;">Generating...</div>
<div style="font-size: 11px; text-align: center; font-style: italic; padding-top: 20px;">Back to <a href="index.html">map page</a>.</div>
 </body>
</html>
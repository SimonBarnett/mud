<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
	<title>Kefka's Discworld MUD Maps</title>
	<link rel="stylesheet" type="text/css" href="MainStyle.css" />
	<meta http-equiv="Content-Type" content="text/html; charset=iso-8859-1" />
	<meta name="author" content="Kefka" />
	<meta name="keywords" content="Discworld MUD maps airk Pratchett search text" />
	<meta name="description" content="A page where you can search for text within Kefka's Discworld MUD maps." />
	<link rel="shortcut icon" href="favicon.ico" />
</head>

 <body onload="document.gen.text.focus();">
	<div align="center">
		<a href="index.html">
			<img src="logo.png" height="103" width="387" alt="Kefka's Discworld MUD Maps" title="Kefka's Discworld MUD Maps" />
		</a>

	<br /><br /><br />

<div class="idea_content" style="border-bottom: solid #073DFE 2px;">
		<h1>Map Text Search</h1>
		<!--
		<p>Marsya has made an awesome and much faster version of this - <a href="http://aqueous-sierra-4070.herokuapp.com/searchform.html" target="_blank">check it out</a>!</p> 
		-->

		<p>Use this page to search for text in my maps.  It's pretty basic, so I'm in no way guaranteeing that it will always work.<br />It's also quite resource intensive and <strong>may take up to 10 seconds to complete</strong>, so please have patience and use it sparingly.</p>

  <form name="gen" method="post" action="search.php" onsubmit="document.getElementById('searching').style.display = 'block';">
		<p><strong>Text to Find:</strong> <input type="text" id="text" name="text" size="10" maxlength="10" value="" /> (2-10 letters only)&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<input type="submit" value="Submit" /></p>
		<p><strong>Text Colour:</strong>
	<input type="radio" name="colour" id="1" value="black" checked="checked" /><label for="1"> Black (labels)</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="colour" id="2" value="grey"  /><label for="2"> Grey (street names)</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;<strong>Include Vertical Text:</strong> <input type="checkbox" name="up" id="u"  /><label for="u"> Yes (will take longer)</label></p>

	<p><strong>Map:</strong>
	<input type="radio" name="map" id="3" value="Ankh-Morpork" checked="checked" /><label for="3"> Ankh-Morpork</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="4" value="Bes_Pelargic"  /><label for="4"> Bes Pelargic</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="5" value="Djelibeybi"  /><label for="5"> Djelibeybi</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="6" value="Ramtops"  /><label for="6"> Ramtops</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="7" value="Genua"  /><label for="7"> Genua</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
	<input type="radio" name="map" id="8" value="Sto_Lat"  /><label for="8"> Sto Lat</label>&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;</p>
  </form>
</div>
<div name="searching" id="searching" style="display: none; text-align: center; color: #FF6600; font-weight: bold; padding-top: 20px;">Searching...</div>
<div style="font-size: 11px; text-align: center; font-style: italic; padding-top: 20px;">Back to <a href="index.html">map page</a>.</div>
 </body>
</html>
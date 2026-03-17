let switches = 0;
let active = false;

function startFocus(){

active = true;

document.getElementById("status").innerText =
"Focus Mode Active";

}

document.addEventListener("visibilitychange", function(){

if(!active) return;

if(document.visibilityState === "hidden"){

switches++;

document.getElementById("count").innerText =
"Tab switches: " + switches;

document.getElementById("status").innerText =
"⚠ Stay focused! You switched tabs.";

if(switches >= 3){

alert("You seem distracted. Try focusing on your study session.");

}

}

});
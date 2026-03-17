let tasks = JSON.parse(localStorage.getItem("tasks")) || [];

function updateDate(){
let today = new Date();
document.getElementById("date").innerText = today.toDateString();
}

function addTask(){

let taskInput = document.getElementById("task");
let category = document.getElementById("category").value;

if(taskInput.value==="") return;

tasks.push({
task:taskInput.value,
category:category,
status:"Pending"
});

localStorage.setItem("tasks",JSON.stringify(tasks));

taskInput.value="";

displayTasks();

}

function displayTasks(){

let list = document.getElementById("taskList");

list.innerHTML="";

let completed=0;

tasks.forEach((t,index)=>{

if(t.status==="Completed") completed++;

let statusColor = t.status === "Completed" ? "#36c98e" : "#ffb84d";

let card=document.createElement("div");
card.className="task-card";

card.innerHTML=
"<div>"+
"<b>"+t.task+"</b><br>"+
"<small>"+t.category+"</small><br>"+
"<span class='task-status' style='color:"+statusColor+"'>"+t.status+"</span>"+
"</div>"+

(t.status==="Completed"
? "<span class='done-label'>Completed</span>"
: "<button class='complete' onclick='completeTask("+index+")'>Done</button>");

list.appendChild(card);

});

document.getElementById("progressText").innerText =
completed + " / " + tasks.length + " Completed";

}

function completeTask(index){

tasks[index].status="Completed";

localStorage.setItem("tasks",JSON.stringify(tasks));

displayTasks();

}

updateDate();
displayTasks();

function highlightToday(){

let today = new Date().getDate();

let days = document.querySelectorAll(".calendar td");

days.forEach(day=>{

if(day.innerText == today){
day.classList.add("today");
}

});

}

highlightToday();
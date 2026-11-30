const $ = (id) => document.getElementById(id);
const today = new Date();
$("today-label").textContent = today.toLocaleDateString(undefined,{weekday:"short",month:"short",day:"numeric",year:"numeric"});
const showMessage = (id, message, error=false) => { const el=$(id); el.textContent=message; el.classList.toggle("error",error); };
async function api(url, options={}) {
  const response = await fetch(url,{headers:{"Content-Type":"application/json"},...options});
  const data = await response.json().catch(()=>({error:"The server returned an invalid response."}));
  if(!response.ok) throw new Error(data.error || "Request failed.");
  return data;
}
async function loadDashboard(){
  try {
    const stats=await api("/api/dashboard-stats");
    $("total-students").textContent=stats.total_students;
    $("marked-today").textContent=stats.marked_today;
    $("present-today").textContent=stats.present_today;
    $("attendance-rate").textContent=stats.attendance_rate+"%";
    const students=await api("/api/students");
    const body=$("student-list");
    body.replaceChildren();
    if(!students.length){const tr=document.createElement("tr");const td=document.createElement("td");td.colSpan=4;td.className="empty";td.textContent="No students yet. Register your first student above.";tr.append(td);body.append(tr);return;}
    students.forEach(s=>{
      const tr=document.createElement("tr");
      [s.name,s.roll_number,s.email||"—",s.attendance_days].forEach(value=>{const td=document.createElement("td");td.textContent=value;tr.append(td);});
      body.append(tr);
    });
  } catch(error){showMessage("student-feedback",error.message,true);}
}
$("student-form").addEventListener("submit",async event=>{
  event.preventDefault();const form=event.currentTarget;const data=Object.fromEntries(new FormData(form));
  try{await api("/api/students",{method:"POST",body:JSON.stringify(data)});form.reset();showMessage("student-feedback","Student registered successfully.");await loadDashboard();}
  catch(error){showMessage("student-feedback",error.message,true);}
});
$("attendance-form").addEventListener("submit",async event=>{
  event.preventDefault();const form=event.currentTarget;const data=Object.fromEntries(new FormData(form));
  try{await api("/api/attendance",{method:"POST",body:JSON.stringify(data)});form.reset();showMessage("attendance-feedback","Attendance saved successfully.");await loadDashboard();}
  catch(error){showMessage("attendance-feedback",error.message,true);}
});
$("refresh-button").addEventListener("click",loadDashboard);
loadDashboard();

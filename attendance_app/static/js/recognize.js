const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => video.srcObject = stream);
function recognize() {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);
    const formData = new FormData();
    const csrf_token = document.querySelector('input[name="csrfmiddlewaretoken"]').value;
    formData.append('image', canvas.toDataURL('image/jpeg'));
    fetch('/recognize/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrf_token
        },
        body: formData
    }).then(response => response.json()).then(data => {
        alert(data.status === 'success' ? `Recognized: ${data.name}` : data.message);
    });
}
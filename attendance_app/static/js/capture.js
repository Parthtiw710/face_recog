let images = [];
const video = document.getElementById('video');
const canvas = document.getElementById('canvas');
const ctx = canvas.getContext('2d');
navigator.mediaDevices.getUserMedia({ video: true })
    .then(stream => video.srcObject = stream);
function capture() {
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    ctx.drawImage(video, 0, 0);
    images.push(canvas.toDataURL('image/jpeg'));
}
document.getElementById('captureForm').addEventListener('submit', function(e) {
    e.preventDefault();
    const csrf_token = document.querySelector('input[name="csrfmiddlewaretoken"]').value;
    const formData = new FormData(this);
    images.forEach((img, i) => formData.append('images', img));
    fetch('/capture/', {
        method: 'POST',
        headers: {
            'X-CSRFToken': csrf_token
        },
        body: formData
    }).then(response => response.json()).then(data => {
        alert(data.status);
        images = [];
    });
});
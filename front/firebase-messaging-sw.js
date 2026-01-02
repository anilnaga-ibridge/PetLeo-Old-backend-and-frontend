importScripts("https://www.gstatic.com/firebasejs/9.x.x/firebase-messaging.js");

const firebaseConfig = {
    apiKey: "AIzaSyBlieVXBzHxDaNQx6QrRQdma2y7YYTiz_k",
    authDomain: "petleo-fbb84.firebaseapp.com",
    projectId: "petleo-fbb84",
    storageBucket: "petleo-fbb84.firebasestorage.app",
    messagingSenderId: "1099324077846",
    appId: "1:1099324077846:web:794aef236b7bddb9268237",
    measurementId: "G-0BTFHN8SPN"
  };

firebase.initializeApp(firebaseConfig);
const messaging = firebase.messaging();

messaging.onBackgroundMessage((payload) => {
  console.log("Received background message ", payload);
  const notificationTitle = payload.notification.title;
  const notificationOptions = {
    body: payload.notification.body,
  };

  self.registration.showNotification(notificationTitle, notificationOptions);
});

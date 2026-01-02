<script setup>
import { getMessaging, getToken, onMessage } from "firebase/messaging";
import { initializeApp } from "firebase/app";
import axios from "axios";

const firebaseConfig = {
  apiKey: "AIzaSyBlieVXBzHxDaNQx6QrRQdma2y7YYTiz_k",
  authDomain: "petleo-fbb84.firebaseapp.com",
  projectId: "petleo-fbb84",
  storageBucket: "petleo-fbb84.firebasestorage.app",
  messagingSenderId: "1099324077846",
  appId: "1:1099324077846:web:794aef236b7bddb9268237",
  measurementId: "G-0BTFHN8SPN"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const messaging = getMessaging(app);

// Request FCM Token
const requestFCMToken = async () => {
  try {
    const token = await getToken(messaging, { vapidKey: "BHEUbUzaggVRXLahEJMD0_YgJkM_4NRsJs316w2gaFKac8trL_lsTtW0XdBpyyIR7s3R8L6_kPSgH07PEk01pv8" });
    if (token) {
      await axios.post("/api/auth/notification/save_fcm_token/", { token });
      console.log("FCM Token saved!");
    }
  } catch (error) {
    console.error("FCM Token error:", error);
    if (error.code === 'messaging/permission-blocked') {
      console.log("User has blocked notifications.");
    }
  }
};

// Listen for messages when app is in foreground
onMessage(messaging, (payload) => {
  console.log("Message received: ", payload);
});
</script>

<template>
  <section>
    <VBtn @click="requestFCMToken">
      Send Message
    </VBtn>
  </section>
</template>


<!-- <script setup>
import { getMessaging, getToken, onMessage } from "firebase/messaging";
import { initializeApp } from "firebase/app";
import axios from "axios";

const firebaseConfig = {
  apiKey: "AIzaSyBlieVXBzHxDaNQx6QrRQdma2y7YYTiz_k",
  authDomain: "petleo-fbb84.firebaseapp.com",
  projectId: "petleo-fbb84",
  storageBucket: "petleo-fbb84.firebasestorage.app",
  messagingSenderId: "1099324077846",
  appId: "1:1099324077846:web:794aef236b7bddb9268237",
  measurementId: "G-0BTFHN8SPN"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const messaging = getMessaging(app);

// Get FCM Token
const requestFCMToken=async() =>{
  try {
    const token = await getToken(messaging, { vapidKey: "BHEUbUzaggVRXLahEJMD0_YgJkM_4NRsJs316w2gaFKac8trL_lsTtW0XdBpyyIR7s3R8L6_kPSgH07PEk01pv8" });
    if (token) {
      await axios.post("/api/auth/notification/save_fcm_token/", { token });
      console.log("FCM Token saved!");
    }
  } catch (error) {
    console.error("FCM Token error:", error);
  }
}

// Listen for messages when app is in foreground
onMessage(messaging, (payload) => {
  console.log("Message received: ", payload);
});

</script>

<template>
    <section>
        <VBtn @click="requestFCMToken()">
            send message
        </VBtn>
    </section>
    
</template> -->
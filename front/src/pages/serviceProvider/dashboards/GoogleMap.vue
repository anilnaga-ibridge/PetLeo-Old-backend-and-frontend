<script setup>
import { onMounted, onUnmounted, ref } from 'vue'; // Vue 2
// import { ref, onMounted, onUnmounted } from 'vue' // Vue 3
import axios from '@axios';
  

const watchId = ref(null)
const googleMapsApiKey = 'AIzaSyC_2E_c_0_9dPgZfZQJDbsUaNP16ggomYw'
const map = ref(null)
const marker = ref(null)
  
const startTracking = () => {
  ('STart btn')
  console.log('navigator.geolocation', navigatoconsole.logr.geolocation)
  if (navigator.geolocation) {
    watchId.value = navigator.geolocation.watchPosition(
      handlePositionUpdate,
      handleError,
      {
        enableHighAccuracy: true,
        timeout: 20000,
        maximumAge: 0,
      },
    )
  } else {
    alert("Geolocation is not supported by this browser.")
  }
}
  
const stopTracking = () => {
  if (watchId.value !== null) {
    navigator.geolocation.clearWatch(watchId.value)
    watchId.value = null
  }
}
  
const handlePositionUpdate = async position => {
  console.log('position', position)
  console.log('position coords', position.coords)

  const { latitude, longitude } = position.coords
  try {
    await axios.post('/api/auth/UserApp/locations/', {
      user_id: '084607e3-64da-4a49-b05e-41af4646c27c', // Replace with actual user ID or session info
      latitude,
      longitude,
    })
  
    console.log('map.value', map.value)

    // Update map
    if (!map.value) {
      map.value = new google.maps.Map(document.getElementById('map'), {
        zoom: 15,
        center: { lat: latitude, lng: longitude },
      })
      marker.value = new google.maps.Marker({
        position: { lat: latitude, lng: longitude },
        map: map.value,
      })
    } else {
      const latLng = new google.maps.LatLng(latitude, longitude)
  
      marker.value.setPosition(latLng)
      map.value.setCenter(latLng)
    }
  } catch (error) {
    console.error('Error sending location:', error)
  }
}
  
const handleError = error => {console.log('lll')
  console.error('Geolocation error:', error)
}
  
onMounted(() => {
  const script = document.createElement('script')

  script.src = `https://maps.googleapis.com/maps/api/js?key=${googleMapsApiKey}`
  script.async = true
  script.defer = true
  document.head.appendChild(script)
})
  
onUnmounted(() => {
  stopTracking()
})
</script>

<template>
  <section>
  <div>
    <VBtn @click="startTracking">
      Start Tracking
    </VBtn>
    <VBtn @click="stopTracking">
      Stop Tracking
    </VBtn>
    <div
      id="map"
      style="height: 500px; width: 100%;"
    />
  </div>
</section>
</template>
  
  <style lang="scss">
  /* Add any necessary styles here */
  </style>
  
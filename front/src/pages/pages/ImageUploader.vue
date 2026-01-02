<script setup>
import axios from '@axios';
import { ref } from 'vue';

const selectedFile = ref(null);
const cartoonImageUrl = ref('');
const loading = ref(false);
const errorMessage = ref('');

// Handle file input change
const handleFileUpload = (event) => {
    const file = event.target.files[0];
    // Validate file type and size
    if (file && file.type.startsWith('image/') && file.size <= 5000000) {  // 5MB limit
        selectedFile.value = file;
        errorMessage.value = ''; // Clear any previous error messages
    } else {
        errorMessage.value = 'Please select a valid image file (under 5MB).';
        selectedFile.value = null;
    }
};

// Upload the image to the server
const uploadImage = async () => {

    if (!selectedFile.value) {
        console.error('No file selected');
        return;
    }
    loading.value = true;
    errorMessage.value = ''; // Clear any previous error messages

    const formData = new FormData();
    formData.append('image', selectedFile.value);

    try {
        const response = await axios.post('/api/upload_image/upload/', formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        });
        cartoonImageUrl.value = response.data.cartoon_image_url;
    } catch (error) {
        errorMessage.value = 'Error uploading image. Please try again.';
        console.error('Error uploading image:', error);
    } finally {
        loading.value = false;
    }
};

</script>

<template>
    <VCol cols="12">
        <!-- File input for image upload -->
        <VFileInput type="file" @change="handleFileUpload" :loading="loading" color="primary" label="Choose Image File"
            class="mb-3" />
        <div v-if="errorMessage" class="error-message" style="color: red; font-size: 14px;">
            {{ errorMessage }}
        </div>
    </VCol>

    <!-- Upload button -->
    <VBtn class="mb-3" prepend-icon="tabler-plus" @click="uploadImage">
        Upload
    </VBtn>

    <!-- Show the cartoonized image once uploaded -->
    <div v-if="cartoonImageUrl">
        <h2>Cartoonized Image</h2>
        <img :src="cartoonImageUrl" alt="Cartoon Image" />
    </div>
</template>

<style lang="scss">
.error-message {
    margin-top: 10px;
    font-weight: bold;
}
</style>

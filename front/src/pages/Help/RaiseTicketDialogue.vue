<script setup>
import { ref } from "vue";
import axios from "axios";
import AppSearchHeaderBg from '@images/pages/app-search-header-bg.png'
import appConfig from '@/services/appConfig'
import { requiredValidator } from '@validators'

const props = defineProps({
  title: {
    type: String,
    required: false,
  },
  subtitle: {
    type: String,
    required: false,
  },
  customClass: {
    type: String,
    required: false,
  },
  isDrawerOpen: {
    type: Boolean,
    required: true,
    },
})
const emit = defineEmits([
  'update:isDrawerOpen',
  'submit',
])
defineOptions({ inheritAttrs: false })

const route = useRoute()

const newTicket = ref({
  subject: "",
  description: "",
  priority: null,
  file: '',
});

const attachment = ref(null);

const selectionItems = ref([
  { title: 'Select Priority', value: null, disabled: true },
  {
    title: 'Low',
    value: 'low'
  },
  {
    title: 'Medium',
    value: 'medium',
  },
  {
    title: 'High',
    value: 'high',
  },
  {
    title: 'Urgent',
    value: 'urgent',
  }
]);

const handleFileUpload = (event) => {
  attachment.value = event.target.files[0];
};

const submitTicket = async () => {
  try {
    let formData = new FormData();
    formData.append("subject", newTicket.value.subject);
    formData.append("description", newTicket.value.description);
    formData.append("priority", newTicket.value.priority);

    if (attachment.value) {
      formData.append("attachment", attachment.value);
    }

   const response =  await axios.post(`/api/auth/support/ticket/create/?userId=${route.query.userId ?? appConfig.USER_ID}`, formData, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    if (response.status === 201) {
      closeNavigationDrawer()
      // alert("Ticket submitted successfully!");
    }

    
  } catch (error) {
    console.error("Error submitting ticket:", error);
  }
};


const closeNavigationDrawer = () => {
    emit('update:isDrawerOpen', false)
}
</script>
<template>
<VDialog v-model="props.isDrawerOpen" max-width="800" @update:model-value="(val) => $emit('update:isDrawerOpen', val)">

<DialogCloseBtn @click="closeNavigationDrawer" />
  <VCard flat :class="props.customClass"
    class="text-center search-header">
    <VCardText :style="`background: url(${AppSearchHeaderBg});`">
      <VCardText class="py-12">
        <h5 class="text-h3 text-center my-6">
          Hello, How can we help?
        </h5>
        <h2 class="text-h6 text-center my-6">
          Common troubleshooting topics: eCommerce, Blogging to payment
        </h2>
      </VCardText>
      <VRow cols="12">
        <VCol cols="4">
          <AppTextField v-model="newTicket.subject" density="comfortable" class="search-header-input mx-auto my-3"
            placeholder='Subject' :rules="[requiredValidator]" />
        </VCol>
        <VCol cols="4">
          <AppSelect :items='selectionItems' item-title='title' item-value='value' v-model="newTicket.priority"
            density="comfortable" class="search-header-input mx-auto my-3" placeholder='Select Priority' :rules="[requiredValidator]" />
        </VCol>
        <VCol cols="4">
          <VFileInput label="File input" class="search-header-input mx-auto my-3" />
        </VCol>
      </VRow>
      <VCol cols="12">
        <AppTextarea v-model="newTicket.description" class="search-header-input mx-auto my-3"
          placeholder="Description" :rules="[requiredValidator]" maxlength="155"/>
      </VCol>
    </VCardText>
    <VBtn @click="submitTicket">Submit Ticket</VBtn>

  </VCard>
</VDialog>
</template>

<style lang="scss" scoped>
.search-header {
  padding: 4rem !important;
  background-size: cover !important;
}

// search input 
.search-header-input {
  border-radius: 0.25rem !important;
  border-radius: 0.375rem !important;
  background-color: rgb(var(--v-theme-surface));
  max-inline-size: 40.125rem !important;

  .v-field__prepend-inner {
    i {
      inset-block-start: 3px !important;

    }
  }
}

@media (max-width: 37.5rem) {
  .search-header {
    padding: 1.5rem !important;
  }
}

// .search-header-w {
//   background-color: rgb(var(--v-theme-surface)) !important;

// }</style>

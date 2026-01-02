<script setup>
import axios from '@axios'
import avatar1 from '@images/avatars/avatar-14.png'
import {
  emailValidator,
  requiredValidator,
} from '@validators'
import { watch } from 'vue'
import { useRoute } from 'vue-router'
import { PerfectScrollbar } from 'vue3-perfect-scrollbar'


const options = ref({
  page: 1,
  itemsPerPage: 10,
  sortBy: [],
  groupBy: [],
  search: undefined,
})

const props = defineProps({
  isDrawerOpen: {
    type: Boolean,
    required: true,
  },
  userData: {
    required: true,
    type: String
  },
  propertyData: {
    required: true,
    type: []
  }
})

const emit = defineEmits([
  'update:isDrawerOpen',
  'userData',
  'propertyData',
])


const route = useRoute()
const isFormValid = ref(false)
const refForm = ref()
const name = ref(props.propertyData ? props.propertyData.name : '')
const unit = ref(props.propertyData ? props.propertyData.unit : '')
const input_type = ref(props.propertyData ? props.propertyData.input_type : '')

const userData = ref('')
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isUpdate = ref(false)
const is_superadmin_registration = ref(true)


const checkEdit = () => {
  if (props.propertyData != null) {
    isUpdate.value = true;
  }
}

checkEdit();

userData.value = JSON.parse(localStorage.getItem('userData'))

// 👉 drawer close
const closeNavigationDrawer = () => {
  emit('update:isDrawerOpen', false)
  nextTick(() => {
    refForm.value?.reset()
    refForm.value?.resetValidation()
  })
}

const handleResponseError = (error) => {
  console.error(error)
  const status = error.response?.data?.status
  snacMsg.value = error.response?.data?.error || 'An error occurred'
  isSnackbarVisible.value = true
  snackbarColor.value = 'error'
}

const handleResponseSuccess = (response) => {
  // Extract the success message from the response if available
  const successMessage = response.data?.message || 'Operation completed successfully.';

  // Update the snackbar message with the success message
  snacMsg.value = successMessage;
  isSnackbarVisible.value = true;  // Show the snackbar
  snackbarColor.value = 'success';  // Set the snackbar to display success styling
}

const onSubmit = () => {
  refForm.value?.validate().then(async ({ valid }) => {
    if (valid) {
      emit('propertyData', {
        name: name.value,
        unit: unit.value,
        input_type: input_type.value,
      })

      try {
        if (!isUpdate.value) {
          const response = await axios.post(`/api/auth/SuperAdmin/vitals/property/create/`, {
            name: name.value,
            unit: unit.value,
            input_type: input_type.value,
          });
          if (response.status == 201) {
            handleResponseSuccess(response)
            closeNavigationDrawer()
          }
        } else {
          await updateOnSubmit()
        }
      } catch (error) {
        handleResponseError(error)
      }
    }
  })
}

const updateOnSubmit = async () => {
  try {
    const response = await axios.post(`/api/auth/SuperAdmin/vitals/property/update/?vitalPropertyId=${props.propertyData.id}`, {
        name: name.value,
        unit: unit.value,
        input_type: input_type.value,
    })
    if (response.status === 200) {
      handleResponseSuccess(response)
      isUpdate.value = false
      closeNavigationDrawer()
    }
  } catch (error) {
    handleResponseError(error)
    console.log(error);

  }
}

const handleDrawerModelValueUpdate = val => {
  emit('update:isDrawerOpen', val)
}
</script>

<template>
  <VNavigationDrawer persistent :width="400" location="end" class="scrollable-content" :model-value="props.isDrawerOpen"
    @update:model-value="handleDrawerModelValueUpdate">
    <!-- 👉 Title -->
    <AppDrawe-rHeaderSection title="Add User" @cancel="closeNavigationDrawer" />

    <PerfectScrollbar :options="{ wheelPropagation: false }">
      <VCard flat>
        <VCardText>
          <!-- <VCardText class="d-flex"> -->
            <!-- 👉 Avatar -->
            <!-- <VAvatar rounded size="100" class="me-6" :image="avatarImg" /> -->

            <!-- 👉 Upload Photo -->
            <!-- <form class="d-flex flex-column justify-center gap-4">
              <div class="d-flex flex-wrap gap-2">
                <VBtn color="primary" @click="refInputEl?.click()">
                  <VIcon icon="tabler-cloud-upload" class="d-sm-none" />
                  <span class="d-none d-sm-block">Upload new photo</span>
                </VBtn>

                <input ref="refInputEl" type="file" name="file" accept=".jpeg,.png,.jpg,GIF" hidden
                  @input="changeAvatar">

                <VBtn type="reset" color="secondary" variant="tonal" @click="resetAvatar">
                  <span class="d-none d-sm-block">Reset</span>
                  <VIcon icon="tabler-refresh" class="d-sm-none" />
                </VBtn>
              </div>

              <p class="text-body-1 mb-0">
                Allowed JPG, GIF or PNG. Max size of 800K
              </p>
            </form> -->
          <!-- </VCardText> -->
          <!-- 👉 Form -->
          <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
            <VRow>
              <!-- 👉 Full name -->
              <VCol cols="12">
                <AppTextField v-model="name" :rules="[requiredValidator]" label="Property Name" />
              </VCol>

              <!-- 👉 Email -->
              <VCol cols="12">
                <AppTextField v-model="unit" :rules="[requiredValidator]" label="Property Unit" />
              </VCol>

              <!-- 👉 Contact -->
              <!-- <VCol cols="12">
                <AppTextField v-model="input_type" :rules="[requiredValidator]" label="Input Type" :maxlength="10" />
              </VCol> -->

              <VCol cols="12">
                <AppSelect v-model="input_type" label="Select Input Type" :rules="[requiredValidator]"
                  :items="[{ title: 'Select', value: 'select' }, { title: 'Number', value: 'number' }, { title: 'Text', value: 'text' },]" />
              </VCol>

              <!-- 👉 Submit and Cancel -->
              <VCol cols="12">
                <VBtn type="submit" class="me-3">
                  {{ isUpdate ? 'Update' : 'Submit' }}
                </VBtn>
                <VBtn type="reset" variant="tonal" color="secondary" @click="closeNavigationDrawer">
                  Cancel
                </VBtn>
              </VCol>
              <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
                <div class="text-center">
                  {{ snacMsg }}
                </div>
              </VSnackbar>
            </VRow>
          </VForm>
        </VCardText>
      </VCard>
    </PerfectScrollbar>
  </VNavigationDrawer>
</template>

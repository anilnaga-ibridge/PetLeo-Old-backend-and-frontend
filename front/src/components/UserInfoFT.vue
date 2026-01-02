<script setup>
import axios from '@axios'
import {
  emailValidator,
  requiredValidator,
} from '@validators'

const refVForm = ref()
const username = ref('')
const email = ref('')
const address = ref('')
const gender = ref('')
const age = ref('')

const isSnackbarVisible = ref(false)
const snacMsg = ref('')
const snackbarColor = ref('success')

const userData = JSON.parse(localStorage.getItem('userData'))


const updateUserInfo = async () => {
  await axios.post(`/api/auth/UserApp/updateUser/?id=${userData.id}`, {
    name: username.value,
    email: email.value,
    address: address.value,
    gender: gender.value,
    age: age.value,
  }).then(r => {
    if (r.status == 200) {
      snacMsg.value = `User details saved successfully.`
      snackbarColor.value = 'success'
      isSnackbarVisible.value = true

      const user_data = r.data

      localStorage.setItem('userData', JSON.stringify(user_data))

      setTimeout(() => {
        window.location.reload()

      }, 3000)
    }

    return null
  }).catch(e => {
    snacMsg.value = 'Error saving the User details! please try again'
    snackbarColor.value = 'error'
    isSnackbarVisible.value = true
    console.error(e)
  })
}

const onSubmit = () => {
  refVForm.value?.validate().then(({ valid: isValid }) => {
    if (isValid)
      updateUserInfo()
  })
}
</script>

<template>
  <VForm ref="refVForm" @submit.prevent="onSubmit">
    <VRow>
      <!-- 👉 Name -->
      <VCol cols="12">
        <VRow no-gutters>
          <VCol cols="12" md="3" class="d-flex align-items-center">
            <label class="v-label text-body-2 text-high-emphasis" for="NameHorizontalIcons">*Name</label>
          </VCol>

          <VCol cols="12" md="9">
            <AppTextField id="usernameHorizontalIcons" v-model="username" prepend-inner-icon="tabler-user"
              placeholder="Name" persistent-placeholder :rules="[requiredValidator]" />
          </VCol>
        </VRow>
      </VCol>

      <!-- 👉 First Name -->
      <!--
        <VCol cols="12">
        <VRow no-gutters>
        <VCol
        cols="12"
        md="3"
        class="d-flex align-items-center"
        >
        <label
        class="v-label text-body-2 text-high-emphasis"
        for="firstNameHorizontalIcons"
        >First Name</label>
        </VCol>

        <VCol
        cols="12"
        md="9"
        >
        <AppTextField
        id="firstNameHorizontalIcons"
        v-model="firstname"
        prepend-inner-icon="tabler-user"
        placeholder="First Name"
        persistent-placeholder
        :rules="[requiredValidator]"
        />
        </VCol>
        </VRow>
        </VCol> 
      -->

      <!-- 👉 Last Name -->
      <!--
        <VCol cols="12">
        <VRow no-gutters>
        <VCol
        cols="12"
        md="3"
        class="d-flex align-items-center"
        >
        <label
        class="v-label text-body-2 text-high-emphasis"
        for="firstNameHorizontalIcons"
        >Last Name</label>
        </VCol>

        <VCol
        cols="12"
        md="9"
        >
        <AppTextField
        id="lastNameHorizontalIcons"
        v-model="lastname"
        prepend-inner-icon="tabler-user"
        placeholder="Last Name"
        persistent-placeholder
        :rules="[requiredValidator]"
        />
        </VCol>
        </VRow>
        </VCol> 
      -->

      <!-- 👉 Email -->
      <VCol cols="12">
        <VRow no-gutters>
          <VCol cols="12" md="3" class="d-flex align-items-center">
            <label class="v-label text-body-2 text-high-emphasis" for="emailHorizontalIcons">*Email</label>
          </VCol>

          <VCol cols="12" md="9">
            <AppTextField id="emailHorizontalIcons" v-model="email" prepend-inner-icon="tabler-mail" placeholder="Email"
              persistent-placeholder :rules="[emailValidator, requiredValidator]" />
          </VCol>
        </VRow>
      </VCol>

      <!-- 👉 Address -->
      <VCol cols="12">
        <VRow no-gutters>
          <VCol cols="12" md="3" class="d-flex align-items-center">
            <label class="v-label text-body-2 text-high-emphasis" for="addressHorizontalIcons">Address</label>
          </VCol>

          <VCol cols="12" md="9">
            <AppTextField id="addressHorizontalIcons" v-model="address" prepend-inner-icon="tabler-user"
              placeholder="Address(Optional)" persistent-placeholder />
          </VCol>
        </VRow>
      </VCol>

      <!-- 👉 Gender -->
      <VCol cols="12">
        <VRow no-gutters>
          <VCol cols="12" md="3" class="d-flex align-items-center">
            <label class="v-label text-body-2 text-high-emphasis" for="genderHorizontalIcons">Gender (Optional)</label>
          </VCol>

          <VCol cols="12" md="9">
            <VRow>
              <VCol cols="4">
                <VCheckbox v-model="gender" value="male" label="Male" prepend-inner-icon="tabler-male" />
              </VCol>
              <VCol cols="4">
                <VCheckbox v-model="gender" value="female" label="Female" prepend-inner-icon="tabler-female" />
              </VCol>
              <VCol cols="4">
                <VCheckbox v-model="gender" value="other" label="Other" prepend-inner-icon="tabler-transgender" />
              </VCol>
            </VRow>
          </VCol>
        </VRow>
      </VCol>


      <!-- 👉 Age -->
      <VCol cols="12">
        <VRow no-gutters>
          <VCol cols="12" md="3" class="d-flex align-items-center">
            <label class="v-label text-body-2 text-high-emphasis" for="ageHorizontalIcons">Age</label>
          </VCol>

          <VCol cols="12" md="9">
            <AppTextField id="ageHorizontalIcons" v-model="age" prepend-inner-icon="tabler-user"
              placeholder="Age(Optional)" persistent-placeholder />
          </VCol>
        </VRow>
      </VCol>

      <!-- 👉 Checkbox -->
      <!--
        <VCol
        offset-md="3"
        cols="12"
        md="9"
        >
        <VCheckbox
        v-model="checkbox"
        label="Remember me"
        />
        </VCol> 
      -->

      <!-- 👉 submit and reset button -->
      <VCol offset-md="3" cols="12" md="9" class="d-flex gap-4">
        <VBtn type="submit">
          Submit
        </VBtn>
        <VBtn color="secondary" type="reset" variant="tonal">
          Reset
        </VBtn>
      </VCol>
    </VRow>
    <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor">
      <div class="text-center">
        {{ snacMsg }}
      </div>
    </VSnackbar>
  </VForm>
</template>

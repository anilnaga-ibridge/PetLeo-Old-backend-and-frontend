<script setup>
import { requiredValidator } from '@/@core/utils/validators';
import AddEditNewRolePermissions from '@/pages/services/CreateRoles/AddEditNewRolePermissions.vue';
import axios from 'axios';
import { watch } from 'vue';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';

const props = defineProps({
    isDrawerOpen: {
        type: Boolean,
        required: true,
    },
    plansData: {
        required: true,
        type: String,
        default: () => [],
    },
    roles: {
        required: true,
        type: []
    },
    services: {
        type: Array,
        default: () => [],
    },
})


const emit = defineEmits([
    'update:isDrawerOpen',
    'plansData',
    'services',
])


// const mappingIds = (data) => {
//     if (data) {
//         let serviceIds = data.map(service => service.id)

//     }
// }


const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refForm = ref()
const isUpdate = ref(false)
const role_name = ref(props.plansData ? props.plansData.role_name : '')
const servicesData = ref(props.plansData ? props.plansData.services : [])

const status = ref(props.plansData ? props.plansData.status : false)
const refInputEl = ref()
const title = ref()
const sub_title = ref()
const description = ref()
const roles = ref()
const role_items = ref([])
const child_services = ref([]);

const isAddRoleDialogVisible = ref(false)



const fetchAllRoles = async () => {
    try {
        const response = await axios.post(`/api/auth/RolesAndPermissions/fetchAllRoles/`,
            {},
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        );
        if (response.status === 200) {
            role_items.value = response.data.roles;
        }
    } catch (error) {
        console.error(error);
        handleResponseError(error)
    }
}
watch(fetchAllRoles)

// const status = ref(true)


const checkEdit = () => {
    if (props.plansData != null) {
        isUpdate.value = true;
    }
}

checkEdit()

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

// 👉 drawer close
const closeNavigationDrawer = () => {
    emit('update:isDrawerOpen', false)
    nextTick(() => {
        refForm.value?.reset()
        refForm.value?.resetValidation()
    })
}

// Get token from storage
let accessToken;

const rawToken = localStorage.getItem('accessToken');

if (!rawToken) {
    throw new Error('No access token found');
}

// Parse token (handle cases where it's stored as JSON string)
try {
    accessToken = JSON.parse(rawToken);

} catch (e) {
    accessToken = rawToken; // If it's not JSON, use directly
}

const onSubmit = async () => {
    let serviceIds = servicesData.value.map(service => service.id)

    refForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            emit('plansData', {
                // role_name: role_name.value,
                // service_ids: servicesData.value,
                // status: status.value,
                title: title.value,
                sub_title: sub_title.value,
                status: status.value,
                description: description.value,
                services: serviceIds[0] == null || serviceIds[0] == undefined ? servicesData.value : serviceIds,
                //child_services: serviceIds[0] == null || serviceIds[0] == undefined ? servicesData.value : serviceIds,
            })
            if (!isUpdate.value) {
                await axios.post('/api/auth/plans/create/', {
                    // role_name: role_name.value,
                    // service_ids: servicesData.value,
                    // status: status.value,
                    title: title.value,
                    sub_title: sub_title.value,
                    status: status.value,
                    description: description.value,
                    services: serviceIds[0] == null || serviceIds[0] == undefined ? servicesData.value : serviceIds,
                    //child_services: serviceIds[0] == null || serviceIds[0] == undefined ? servicesData.value : serviceIds,
                },
                     {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
                ).then((response) => {
                    if (response.status === 201) {
                        isUpdate.value = false
                        closeNavigationDrawer()
                        handleResponseSuccess(response)
                    }
                }).catch((e) => {
                    console.error(e);
                    handleResponseError(e)
                })
            } else {
                await onUpdateRole()
            }
        }
    })
}

watch(servicesData, (newValue) => {
    if (newValue) {
        return newValue
    }
})

const onUpdateRole = async () => {
    // let serviceIds = servicesData.value.map(service => service.id)
    let serviceIds = servicesData.value.map(service => service.id)

    try {
        const response = await axios.post(`/api/auth/plans/update/?pk=${props.plansData.id}`, {
            role_name: role_name.value,
            service_ids: serviceIds[0] == null || serviceIds[0] == undefined ? servicesData.value : serviceIds,
            status: status.value,
        },
        {
            headers: {
                Authorization: `Bearer ${accessToken}`,
                "Content-Type": "application/json"
            }
        }
        )
        if (response.status === 200) {
            handleResponseSuccess(response)
            closeNavigationDrawer()
        }
    } catch (error) {
        handleResponseError(error)
    }
}

const handleDrawerModelValueUpdate = val => {
    emit('update:isDrawerOpen', val)
}


const permissionMethod = () => {
    isAddRoleDialogVisible.value = true;
}
</script>

<template>
    <section>
        <VNavigationDrawer persistent :width="400" location="end" class="scrollable-content"
            :model-value="props.isDrawerOpen" @update:model-value="handleDrawerModelValueUpdate">
            <!-- 👉 Title -->
            <AppDrawerHeaderSection title="Create Category" @cancel="closeNavigationDrawer" />

            <PerfectScrollbar :options="{ wheelPropagation: false }">
                <VCard flat>
                    <VCardText>
                        <!-- <VCardText class="d-flex">
                        <VAvatar rounded size="100" class="me-6" :image="avatarImg" />

                        <form class="d-flex flex-column justify-center gap-4">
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
                        </form>
                    </VCardText> -->

                        <!-- 👉 Form -->
                        <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
                            <VRow>
                                <!-- 👉 Services -->
                                <!-- <VCol cols="12">
                                <AppSelect v-if="services" v-model="servicesData" :items="services" item-title="display" item-value="id"
                                    label="Select Services" placeholder="Select Services" :rules="[requiredValidator]"
                                    multiple chips />
                            </VCol> -->


                                <!-- 👉 Roles -->
                                <VCol cols="12">
                                    <AppSelect v-model="roles" :items="role_items" item-title="role_name"
                                        item-value="id" label="Select Role" placeholder="Select Role"
                                        :rules="[requiredValidator]" chips />
                                </VCol>

                                <!-- 👉 Role Name -->
                                <VCol cols="12">
                                    <AppTextField v-model="title" label="Plan Title" placeholder="Plan Title"
                                        :rules="[requiredValidator]" />
                                </VCol>

                                <VCol cols="12">
                                    <AppTextField v-model="sub_title" label="Sub Title" placeholder="Sub Title"
                                        :rules="[requiredValidator]" />
                                </VCol>

                                <VCol cols="12">
                                    <AppTextField v-model="description" label="Description" placeholder="Description"
                                        :rules="[requiredValidator]" />
                                </VCol>

                                <VCol cols="6">
                                    <VBtn @click="permissionMethod">Permissions</VBtn>
                                </VCol>

                                <!-- 👉 Status -->
                                <VCol cols="6">
                                    <VSwitch v-model="status" label="Status" />
                                </VCol>



                                <VSpacer />

                                <div class="layout-footer">
                                    <div class="footer-content-container">
                                        <!-- 👉 Submit and Cancel -->
                                        <VCol cols="12" class="styleBtns">
                                            <VBtn type="submit" class="me-3">
                                                {{ isUpdate ? 'Update' : 'Submit' }}
                                            </VBtn>
                                            <VBtn type="reset" variant="tonal" color="secondary"
                                                @click="closeNavigationDrawer">
                                                Cancel
                                            </VBtn>
                                        </VCol>
                                    </div>
                                </div>
                            </VRow>
                        </VForm>
                    </VCardText>
                </VCard>
            </PerfectScrollbar>
        </VNavigationDrawer>

        <AddEditNewRolePermissions v-if="isAddRoleDialogVisible" v-model:is-dialog-visible="isAddRoleDialogVisible"
            :update-data="updateRoleData ?? null" :roles-data="roles" />

        <VSnackbar v-model="isSnackbarVisible" timeout="1000" :color="snackbarColor" location="bottom start"
            transition="scroll-y-reverse-transition">
            <div>
                {{ snacMsg }}
            </div>
            <template #actions>
                <VBtn style="background-color: aliceblue !important;" color="primary"
                    @click="isSnackbarVisible = false">
                    Close
                </VBtn>
            </template>
        </VSnackbar>
    </section>

</template>

<style lang="css">
.styleBtns {
    margin-left: -26px !important;
}

.removePaddingchips {
    padding: 0;
}
</style>

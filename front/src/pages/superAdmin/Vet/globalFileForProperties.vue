<script setup>
import { paginationMeta } from '@/@fake-db/utils'
import appConfig from '@/services/appConfig'
import AddNewDynamicPropertyDialog from '@/views/superAdmin/AddNewDynamicPropertyDialog.vue'
import axios from '@axios'
import { watch } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'

const props = defineProps({

    moduleData: {
        required: true,
        type: String,
    },
    allModuledata: {
        require: true,
        type: []
    }

})

const searchQuery = ref('')
const selectedPlan = ref()
const selectedUnit = ref()
const selectedInputType = ref()
const totalPage = ref(1)
const totalUsers = ref(0)

const users = ref([])
const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')

const propertyIdToDelete = ref()
const isDeleteDialogVisible = ref(false)
const editComplaintsPropertyData = ref(null)

const isAddNewComplaintsPropertyDialogVisible = ref(false)
const isEditComplaintsPropertyDialogVisible = ref(false)

const options = ref({
    page: 1,
    itemsPerPage: 10,
    sortBy: [],
    groupBy: [],
    search: undefined,
})

// Headers
const headers = [
    {
        title: 'Property Name',
        key: 'name',
    },
    {
        title: 'Property Units',
        key: 'unit',
    },
    {
        title: 'Input Type',
        key: 'input_type',
    },
    {
        title: 'Actions',
        key: 'actions',
        sortable: false,
    },
]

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

 const accessToken = ref()

  const rawToken = localStorage.getItem('accessToken');
  if (!rawToken) {
    throw new Error('No access token found');
  }

  // Parse token (handle cases where it's stored as JSON string)
  try {
    accessToken.value = JSON.parse(rawToken);
  } catch (e) {
    accessToken.value = rawToken; // If it's not JSON, use directly
  }

const fetchAllDynamicPropertiesByModule = async () => {
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/dynamic/property/fetchByModule/`, {
            module: props.moduleData.id,
            q: searchQuery.value,
            units: selectedUnit.value,
            input_types: selectedInputType.value,

            options: options.value,
            page_size: options.value.itemsPerPage || 10,
            page: options.value.page || 1,
            created_by: appConfig.USER_ID
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        );
        if (response.status === 200) {
            console.log('fetchAllDynamicPropertiesByModule-ress', response.data);

            users.value = response.data.results;
            // users.value = data;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
        }

        // totalUsers.value = data.count;
    } catch (error) {
        handleResponseError(error)
        console.log(error);
    }
};

const editComplaintsProperty = async data => {
    editComplaintsPropertyData.value = data

    isAddNewComplaintsPropertyDialogVisible.value = true
    isEditComplaintsPropertyDialogVisible.value = true
}

const confirmDelete = (data) => {

    propertyIdToDelete.value = data.id
    isDeleteDialogVisible.value = true
}

const deleteDynamicProperty = async (id) => {
    if (propertyIdToDelete.value) {
        try {
            const response = await axios.post(`/api/auth/SuperAdmin/dynamic/property/delete/`,
                {
                    propertyId: propertyIdToDelete.value
                },
                {
                    headers: {
                        'Authorization': `Bearer ${accessToken}`,
                        'Content-Type': 'application/json'
                    }
                }
            )
            if (response.status == 204) {
                isDeleteDialogVisible.value = false
                await fetchAllDynamicPropertiesByModule()
                handleResponseSuccess(response)

            }
        } catch (error) {
            handleResponseError(error)
            console.log(error);
        }
    }
}

const addNewModule = () => {
    editComplaintsPropertyData.value = null;
    isAddNewComplaintsPropertyDialogVisible.value = true
}
watch(fetchAllDynamicPropertiesByModule)
watch(isAddNewComplaintsPropertyDialogVisible, (newValue, oldvalue) => {
    if (!newValue == oldvalue) {
        fetchAllDynamicPropertiesByModule()
    }
})
watch([searchQuery, selectedInputType, selectedPlan, selectedUnit, options], () => {
    fetchAllDynamicPropertiesByModule();
})
</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard :title="props.moduleData.name + ' ' + 'Properties'">

                    <VCardText class="d-flex py-4 gap-4">
                        <div class="me-3 d-flex gap-3">
                            <AppSelect :model-value="options.itemsPerPage" :items="[
                                { value: 10, title: '10' },
                                { value: 25, title: '25' },
                                { value: 50, title: '50' },
                                { value: 100, title: '100' },
                                { value: -1, title: 'All' },
                            ]" style="width: 6.25rem !important;"
                                @update:model-value="options.itemsPerPage = parseInt($event, 10)" />
                        </div>
                        <VSpacer />


                        <div class="app-user-search-filter d-flex align-center flex-wrap gap-4">
                            <div style="inline-size: 10rem !important;">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                            </div>

                            <VBtn class="ml-3" prepend-icon="tabler-plus" @click="addNewModule()">
                                Add New
                            </VBtn>
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">

                        <template #item.name="{ item }">
                            <div class="d-flex align-center gap-3">
                                <!-- Main property name chip -->
                                <VChip label color="warning" class="text-capitalize">
                                    {{ item.raw.name }}
                                </VChip>

                                <!-- Primary field indicator chip (only if it's the primary) -->
                                <VChip v-if="item.raw.is_identifier" label size="small" color="primary"
                                    variant="elevated" class="text-white">
                                    Primary
                                </VChip>
                            </div>
                        </template>



                        <!-- 👉 Role -->
                        <template #item.unit="{ item }">
                            <div class="d-flex align-center gap-4">
                                <span class="text-capitalize">{{ item.raw.unit }}</span>
                            </div>
                        </template>

                        <template #item.input_type="{ item }">
                            <span class="text-capitalize font-weight-medium">{{ item.raw.input_type }}</span>
                        </template>


                        <!-- Actions -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.raw)">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editComplaintsProperty(item.raw)">
                                <VIcon color="primary" icon="tabler-edit" />
                            </IconBtn>
                        </template>

                        <!-- pagination -->
                        <template #bottom>
                            <VDivider />
                            <div
                                class="d-flex align-center justify-sm-space-between justify-center flex-wrap gap-3 pa-5 pt-3">
                                <p class="text-sm text-disabled mb-0">
                                    {{ paginationMeta(options, totalUsers) }}
                                </p>

                                <VPagination v-model="options.page"
                                    :length="Math.ceil(totalUsers / options.itemsPerPage)"
                                    :total-visible="$vuetify.display.xs ? 1 : Math.ceil(totalUsers / options.itemsPerPage)">
                                    <template #prev="slotProps">
                                        <VBtn variant="tonal" color="default" v-bind="slotProps" :icon="false">
                                            Previous
                                        </VBtn>
                                    </template>

                                    <template #next="slotProps">
                                        <VBtn variant="tonal" color="default" v-bind="slotProps" :icon="false">
                                            Next
                                        </VBtn>
                                    </template>
                                </VPagination>
                            </div>
                        </template>
                    </VDataTableServer>
                    <!-- SECTION -->
                </VCard>

                <AddNewDynamicPropertyDialog v-if="isAddNewComplaintsPropertyDialogVisible"
                    v-model:isDialogOpen="isAddNewComplaintsPropertyDialogVisible"
                    :propertyData="isEditComplaintsPropertyDialogVisible ? editComplaintsPropertyData : null"
                    :propertyModule="props.moduleData" :allModuledata="props.allModuledata" />

            </VCol>
        </VRow>

        <VDialog v-model="isDeleteDialogVisible" max-width="400px">
            <VCard>
                <VCardTitle class="headline">Confirm Deletion</VCardTitle>
                <VCardText>Are you sure you want to delete this boarder?</VCardText>
                <VCardActions>
                    <VSpacer />
                    <VBtn color="primary" text @click="isDeleteDialogVisible = false">
                        Cancel
                    </VBtn>
                    <VBtn color="error" text @click="deleteDynamicProperty">
                        Delete
                    </VBtn>
                </VCardActions>
            </VCard>
        </VDialog>
        <VSnackbar v-model="isSnackbarVisible" timeout="1000" :color="snackbarColor" location="bottom start"
            transition="scroll-y-reverse-transition">
            <div class="text-center">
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

<style lang="scss">
.app-user-search-filter {
    inline-size: 20rem !important;
}

.text-capitalize {
    text-transform: capitalize;
}

.user-list-name:not(:hover) {
    color: rgba(var(--v-theme-on-background), var(--v-medium-emphasis-opacity));
}

.icongreen {
    // color: rgb(10, 241, 10)
    color: #28C76F !important;
}

.iconred {
    color: red !important;
}
</style>

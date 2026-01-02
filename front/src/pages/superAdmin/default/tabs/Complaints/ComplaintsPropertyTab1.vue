<script setup>
import { avatarText } from '@/@core/utils/formatters'
import { paginationMeta } from '@/@fake-db/utils'
import { fetchAllMainServicesList } from '@/apiServices/StaticServices/api'
import { useUserListStore } from '@/views/apps/user/useUserListStore'
import AddNewDynamicPropertyDialog from '@/views/superAdmin/AddNewDynamicPropertyDialog.vue'
import axios from '@axios'
import { watch } from 'vue'
import { VDataTableServer } from 'vuetify/labs/VDataTable'

const userListStore = useUserListStore()
const searchQuery = ref('')
const selectedRole = ref()
const selectedPlan = ref()
const selectedStatus = ref()
const selectedUnit = ref()
const selectedInputType = ref()
const totalPage = ref(1)
const totalUsers = ref(0)
const users = ref([])
const serviceItems = ref([])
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

const fetchAllComplaintsProperties = async () => {
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/dynamic/property/fetchByModule/`, {
            module: 'complaints',
            q: searchQuery.value,
            units: selectedUnit.value,
            input_types: selectedInputType.value,
            options: options.value,
            page_size: options.value.itemsPerPage || 10,
            page: options.value.page || 1,
        });
        if (response.status === 200) {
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

const deleteComplaintsProperty = async (id) => {
    
    if (propertyIdToDelete.value) {
        try {
            const response = await axios.post(`/api/auth/SuperAdmin/dynamic/property/delete/?propertyId=${propertyIdToDelete.value}`, {
            })
            if (response.status == 204) {
                isDeleteDialogVisible.value = false
                await fetchAllComplaintsProperties()
                handleResponseSuccess(response)

            }
        } catch (error) {
            handleResponseError(error)
            console.log(error);
        }
    }
}

const units = ref([
//   { title: 'Select Unit', value: null, disabled: true },
  {
    title: 'Celsius',
    value: 'celsius'
  },
  {
    title: 'Fahrenheit',
    value: 'fahrenheit',
  },
  {
    title: 'BPM (Beats Per Minute)',
    value: 'bpm',
  },
  {
    title: 'mmHg (Millimeter of Mercury)',
    value: 'mmHg',
  },
  {
    title: 'Breaths/Minute',
    value: 'breaths/minute',
  },
  {
    title: 'KG (Kilo Grams)',
    value: 'kg',
  },
  {
    title: 'Percentage (%)',
    value: 'percentage'
  },
  {
    title: 'Years',
    value: 'years',
  },
  {
    title: 'mg/dL (milligrams per deciliter)',
    value: 'mg/dL'
  },
  {
    title: 'mmol/L (millimoles per liter)',
    value: 'mmol/dL'
  },
  {
    title: 'NA (Not Applicable)',
    value: 'NA'
  }

]);

const input_types = ref([
    {
        title: 'Number',
        value: 'number',
    },
    {
        title: 'Text',
        value: 'text'
    },
])

const addNewVitalProperty = () => {
    editComplaintsPropertyData.value = null;
    isAddNewComplaintsPropertyDialogVisible.value = true
}
watch(fetchAllComplaintsProperties)
watch(isAddNewComplaintsPropertyDialogVisible, (newValue, oldvalue) => {
    if (!newValue == oldvalue) {
        fetchAllComplaintsProperties()
    }
})
watch([searchQuery, selectedPlan, selectedRole, selectedInputType, selectedStatus, selectedUnit, serviceItems], () => {
    fetchAllComplaintsProperties()
})
</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard title="Search Filter">
                    <!-- 👉 Filters -->
                    <!-- <VCardText>
                        <VRow class="d-flex">
                            <VCol cols="12" sm="3">
                                <AppSelect v-model="selectedUnit" placeholder="Select Units" :items="units" item-title="title" item-value="value" clearable
                                    clear-icon="tabler-x" />
                            </VCol>
                            <VCol cols="12" sm="3">
                                <AppSelect v-model="selectedPlan" placeholder="Select Input Type" :items="input_types"  item-title="title" item-value="value" clearable
                                    clear-icon="tabler-x" />
                            </VCol>

                            <VCol cols="12" sm="3">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                            </VCol>

                            <VCol cols="12" sm="3">
                                <VBtn prepend-icon="tabler-plus" @click="addNewVitalProperty()">
                                    Add New Property
                                </VBtn>
                            </VCol>

                        </VRow>
                    </VCardText>

                    <VDivider /> -->

                    <VCardText class="d-flex flex-wrap py-4 gap-4">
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
                            
                        
                            <!-- 👉 Select Role -->
                           <div style="inline-size: 10rem !important;">
                                <AppSelect v-model="selectedUnit" placeholder="Select Units" :items="units" item-title="title" item-value="value" clearable
                                    clear-icon="tabler-x" />
                           </div>
                            <!-- 👉 Select Plan -->
                           <div style="inline-size: 12rem !important;">
                                <AppSelect v-model="selectedPlan" placeholder="Select Input Type" :items="input_types"  item-title="title" item-value="value" clearable
                                    clear-icon="tabler-x" />
                           </div>

                           <div style="inline-size: 10rem !important;">
                                <AppTextField v-model="searchQuery" placeholder="Search" density="compact" />
                           </div>

                           <div>
                                <VBtn prepend-icon="tabler-plus" @click="addNewVitalProperty()">
                                    Add New Property
                                </VBtn>
                            </div>

                      
                        </div>
                    </VCardText>

                    <VDivider />

                    <!-- SECTION datatable -->
                    <VDataTableServer v-model:items-per-page="options.itemsPerPage" v-model:page="options.page"
                        :items="users" :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">


                        <!-- Plan -->
                        <template #item.name="{ item }">
                            <div class="d-flex align-center gap-4">
                                <VChip label color="warning" class="text-capitalize">{{ item.raw.name }}</VChip>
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

                <AddNewDynamicPropertyDialog v-if="isAddNewComplaintsPropertyDialogVisible" v-model:isDialogOpen="isAddNewComplaintsPropertyDialogVisible"
                :propertyData="isEditComplaintsPropertyDialogVisible ? editComplaintsPropertyData : null"
                 propertyType="complaints"/>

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
                    <VBtn color="error" text @click="deleteComplaintsProperty">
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
    inline-size: 48rem !important;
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

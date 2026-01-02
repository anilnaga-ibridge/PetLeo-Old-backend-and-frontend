<script setup>
import { ref, onMounted, watch, nextTick } from 'vue';
import axios from '@axios';
import { paginationMeta } from '@/@fake-db/utils';
import { VDataTableServer } from 'vuetify/labs/VDataTable';
// import AddNewDynamicPropertyDialog from '@/views/superAdmin/AddNewDynamicPropertyDialog.vue';
import CommonDrawer from './CommonDrawer.vue';
import appConfig from '@/services/appConfig';


const props = defineProps({
    moduleData: {
        required: true,
        type: Object,
    },
    allModuledata: {
        required: true,
        type: Array,
    }
});

const totalPage = ref(1)
const totalUsers = ref(0);
const options = ref({
    page: 1,
    itemsPerPage: 10,
    sortBy: [],
    search: '',
});

const isSnackbarVisible = ref(false);
const snackbarColor = ref('success');
const snacMsg = ref('');

const users = ref([]);
const headers = ref([]);
const isDeleteDialogVisible = ref(false);
const ValueIdToDelete = ref(null);
const editDynamicValuesData = ref(null);
const isAddNewDynamicValueDialogVisible = ref(false);
const isEditDynamicValuesDialogVisible = ref(false);
const ModuleData = ref(null);

const handleResponseError = (error) => {
    console.error(error);
    snacMsg.value = error.response?.data?.error || 'An error occurred';
    isSnackbarVisible.value = true;
    snackbarColor.value = 'error';
};

const handleResponseSuccess = (message) => {
    snacMsg.value = message || 'Operation completed successfully';
    isSnackbarVisible.value = true;
    snackbarColor.value = 'success';
};

const formatProperties = (data) => {
    const tableHeaders = data.properties.map((prop) => ({ title: prop.name, key: prop.key, cellClass: 'dynamic-text-cell' }));
    tableHeaders.push({ title: 'Created At', key: 'created_at', cellClass: 'dynamic-text-cell' });
    tableHeaders.push({ title: 'Actions', key: 'actions', sortable: false });

    const results = data.properties.flatMap((prop) =>
        prop.values.map((val) => ({ [val.property_key]: val.value }))
    );

    return { tableHeaders, results };
};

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


const fetchAllMainData = async () => {
    if (!props.moduleData?.id) return;
    try {
        const response = await axios.post(`/api/auth/SuperAdmin/default/params/values/fetchEverything/?module=${props.moduleData?.id}`, {
            options: options.value,
            page_size: options.value.itemsPerPage || -1,
            page: options.value.page || 1,
            created_by: appConfig.USER_ID
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        )
        if (response.status === 200) {
            ModuleData.value = response.data;
            totalUsers.value = response.data.total_count;
            totalPage.value = response.data.pages;
            console.log('response.data', response.data)
            const { tableHeaders, results } = formatProperties(response.data);
            headers.value = tableHeaders;

            // users.value = results;
            totalUsers.value = results.length;
            await nextTick();
        }
    } catch (error) {
        handleResponseError(error);
    }
};

const fetchAllDynamicValues = async () => {
    if (props.moduleData?.id) {
        try {
            const response = await axios.post(`/api/auth/SuperAdmin/dynamic-form/fetchAll/`, {
                options: options.value,
                page_size: options.value.itemsPerPage || -1,
                page: options.value.page || 1,
                module_id: props.moduleData.id,
                module_name: props.moduleData.name,
                created_by: appConfig.USER_ID
            },
                {
                    headers: {
                        'Authorization': `Bearer ${accessToken}`,
                        'Content-Type': 'application/json'
                    }
                }
            )
            if (response.status === 200) {
                console.log('fetchAllDynamicValues-response:', response.data);

                users.value = response.data.records;
                totalUsers.value = response.data.total_count;
                totalPage.value = response.data.pages;
                await nextTick();
            } if (response.status === 204) {
                snacMsg.value = 'No data available, Click Add new now.';
                isSnackbarVisible.value = true;
                snackbarColor.value = 'success';
            }
        } catch (error) {
            // console.log(error);
            handleResponseError(error)

        }
    }

}

onMounted(async () => {
    await fetchAllMainData();
    await fetchAllDynamicValues();

});

watch(() => props.moduleData, async () => {
    await fetchAllMainData();
    await fetchAllDynamicValues();

}, { deep: true });

const editDynamicValues = (data) => {
    editDynamicValuesData.value = data;
    isAddNewDynamicValueDialogVisible.value = true;
    isEditDynamicValuesDialogVisible.value = true;
};

const confirmDelete = (data) => {
    ValueIdToDelete.value = data;
    isDeleteDialogVisible.value = true;
};

const deleteComplaintsProperty = async () => {
    if (!ValueIdToDelete.value) return;
    try {
        const response = await axios.post('/api/auth/SuperAdmin/dynamic-form/delete/', {
            module_id: props.moduleData.id,
            module_name: props.moduleData.name,
            id: ValueIdToDelete.value
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        );

        if (response.status === 200) {
            isDeleteDialogVisible.value = false
            handleResponseSuccess('Record deleted successfully.');
            await fetchAllDynamicValues();

        }
    } catch (error) {
        handleResponseError(error);
    }
};

const addNew = () => {
    editDynamicValuesData.value = null;
    isAddNewDynamicValueDialogVisible.value = true;
};
watch(isAddNewDynamicValueDialogVisible, (oldValue, newValue) => {
    if (newValue != oldValue) {
        fetchAllDynamicValues()

    }
})

const formatText = (value) => {
    if (!value) return ''
    return value.toString().match(/.{1,50}/g)?.join('<br>') || value
}

const getColumnValue = (item, column) => {
    if (!item || !column || !column.key) return 'N/A' // Prevent errors

    // Try getting value from 'columns' first (where actual data seems to be stored)
    return item.columns?.[column.key] || item.raw?.[column.key] || 'N/A'
}
const formatLongText = (value) => {
    if (!value) return '';

    // Insert a line break every 20 characters
    return typeof value === 'string' && value.length > 20
        ? value.match(/.{1,20}/g)?.join('<br>')
        : value;
}

const exportDynamicTable = async () => {
    const fileFormat = 'csv'

    try {
        const response = await axios.post(`/api/auth/SuperAdmin/dynamic-form/file/export/`, {
            module_id: props.moduleData?.id,
            module_name: props.moduleData?.name,
            format: fileFormat,
            responseType: 'blob', // 👈 important to handle file 
        },
            {
                headers: {
                    'Authorization': `Bearer ${accessToken}`,
                    'Content-Type': 'application/json'
                }
            }
        )

        const contentType = response.headers['content-type']
        const blob = new Blob([response.data], { type: contentType })

        const fileExtension = fileFormat === 'csv' ? 'csv' : 'xlsx'
        const fileName = `${props.moduleData?.name}_export.${fileExtension}`

        const link = document.createElement('a')
        link.href = window.URL.createObjectURL(blob)
        link.setAttribute('download', fileName)
        document.body.appendChild(link)
        link.click()
        link.remove()
        window.URL.revokeObjectURL(link.href)
    } catch (error) {
        console.log('Export failed:', error)
        // Show a toast/snackbar if needed
    }
}

const fileInput = ref(null)

const triggerFileSelect = () => {
    fileInput.value?.click()
}

const handleFileChange = async (event) => {
    const file = event.target.files[0]
    if (!file) return

    const formData = new FormData()
    formData.append('file', file)
    formData.append('module_id', props.moduleData?.id) // 👈 You can make this dynamic
    formData.append('module_name', props.moduleData?.name)

    try {
        const res = await axios.post('/api/auth/SuperAdmin/dynamic-form/file/import/', formData, {
            headers: {
                'Authorization': `Bearer ${accessToken}`,
                'Content-Type': 'multipart/form-data',
            },
        }
    )

        // Show success message here
        if (res.status == 201 || res.status == 200) {
            fetchAllDynamicValues()
            console.log('api called6.');

        }
    } catch (err) {
        console.log('File import failed:', err)
        // Show error message here
    }
}

</script>

<template>
    <section>
        <VRow>
            <VCol cols="12">
                <VCard :title="props.moduleData.name + ' ' + 'Values'">
                    <VCardText class="d-flex py-4 gap-4">
                        <div class="me-3 d-flex gap-3">
                            <AppSelect :model-value="options.itemsPerPage" :items="[
                                { value: 10, title: '10' },
                                { value: 25, title: '25' },
                                { value: 50, title: '50' },
                                { value: 100, title: '100' },
                                { value: -1, title: 'All' },
                            ]" style="width: 4.25rem !important;"
                                @update:model-value="options.itemsPerPage = parseInt($event, 10)" />
                        </div>
                        <VSpacer />

                        <div class="app-user-search-filter d-flex align-center flex-wrap gap-4">

                            <VBtn variant="tonal" color="secondary" prepend-icon="tabler-screen-share"
                                @click="exportDynamicTable">
                                Export
                            </VBtn>

                            <!-- Hidden file input -->
                            <input type="file" ref="fileInput" @change="handleFileChange" accept=".csv, .xlsx"
                                style="display: none" />

                            <!-- Import button -->
                            <VBtn class="ml-3" variant="tonal" color="secondary" prepend-icon="tabler-arrow-narrow-down"
                                @click="triggerFileSelect">
                                Import
                            </VBtn>

                            <VBtn class="ml-3" prepend-icon="tabler-plus" @click="addNew()">
                                Add New
                            </VBtn>


                        </div>
                    </VCardText>
                    <VDivider />

                    <VDataTableServer v-if="headers.length > 0 && users.length > 0"
                        v-model:items-per-page="options.itemsPerPage" v-model:page="options.page" :items="users"
                        :items-length="totalUsers" :headers="headers" class="text-no-wrap"
                        @update:options="options = $event">

                        <!-- Actions -->
                        <template #item.actions="{ item }">
                            <IconBtn @click="confirmDelete(item.value)">
                                <VIcon color="error" icon="tabler-trash" />
                            </IconBtn>

                            <IconBtn @click="editDynamicValues(item.raw)">
                                <VIcon color="primary" icon="tabler-edit" />
                            </IconBtn>
                        </template>

                        <!-- pagination -->
                        <template #bottom>
                            <VDivider />
                            <div
                                class="d-flex align- justify-sm-space-between justify-center flex-wrap gap-3 pa-5 pt-3">
                                <p class="text-sm text-disacenterbled mb-0">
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
                    <div v-else>
                        <h4 class="text-center py-4 font-italic">NO DATA</h4>
                    </div>
                </VCard>

            </VCol>
        </VRow>
        <!-- 👉 Add New User -->
        <CommonDrawer v-if="isAddNewDynamicValueDialogVisible" v-model:isDrawerOpen="isAddNewDynamicValueDialogVisible"
            :editData="isEditDynamicValuesDialogVisible ? editDynamicValuesData : null"
            :moduleData="moduleData ? moduleData : null" @user-data="addNewUser" />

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

<style lang="scss" scoped>
.wrap-text {
    white-space: normal !important;
    word-break: break-word;
    overflow-wrap: break-word;
}

.app-user-search-filter {
    inline-size: 26rem !important;
}

.text-capitalize {
    text-transform: capitalize !important;
}

.user-list-name:not(:hover) {
    color: rgba(var(--v-theme-on-background), var(--v-medium-emphasis-opacity)) !important;
}

.icongreen {
    // color: rgb(10, 241, 10)
    color: #28C76F !important;
}

.iconred {
    color: red !important;
}

:deep(.v-data-table td) {
    white-space: normal !important;
    word-break: break-word !important;
    vertical-align: top !important;
    /* Align text to top */
    padding: 10px !important;
    /* More spacing */
}

:deep(.dynamic-text-cell) {
    white-space: normal !important;
    word-break: break-word !important;
    max-width: 300px;
    /* Optional: Limit column width */
    min-width: 120px;
    /* Optional: Prevent collapsing */
    vertical-align: top !important;
    padding-top: 10px !important;
}


/* Optional: Add line clamping for very long content */
:deep(.dynamic-text-cell.clamped) {
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
}
</style>

<script setup>
import { requiredValidator } from '@/@core/utils/validators';
import appConfig from '@/services/appConfig';
// import SelectBoardingCustomerDrawer from '@/views/services/Boarding/selectBoarderCustomerDrawer.vue';
import axios from 'axios';
import { ref, watch } from 'vue';
import { PerfectScrollbar } from 'vue3-perfect-scrollbar';
import AppSearchHeaderBg from '@images/pages/app-search-header-bg.png'


const route = useRoute()

const props = defineProps({
    isNewPetDrawerOpen: {
        type: Boolean,
        required: true,
    },
    viewBreeds: {
        type: Boolean,
        required: true,
    },
    petTypeData: {
        required: true,
        type: String,
    },
    editTypeData: {
        required: false,
        type: String,
    },
})

const emit = defineEmits([
    'update:isNewPetDrawerOpen',

])

const weightUnitItems = ref(['kg', 'g', 'mg'])
const heightUnitItems = ref(['cm', 'm', 'ft'])

const snacMsg = ref('')
const isSnackbarVisible = ref(false)
const snackbarColor = ref('success')
const isFormValid = ref(false)
const refForm = ref()
const userData = ref();
const isUpdate = ref(false)
const petType = ref(props.petTypeData ? props.petTypeData.name : props.editTypeData ? props.editTypeData.name : '');
const breeds = ref(props.editTypeData ? props.editTypeData.breeds : []);
const isSelectBoardingCustomerDrawer = ref(false)


// const petTypeItems = ref([
//     'Dog', 'Cat', 'Bird', 'Rabbit', 'Ferrets', 'Pigs', 'Gerbils',
//     'Hamsters', 'Chinchillas', 'Rats', 'Mice', 'Guinea_Pig',
//     'Reptiles', 'Aquatic', 'Squirrel', 'Horse'
// ]);

const breedOptions = {
    // Aquatic: ['Goldfish', 'Betta', 'Guppy', 'Turtle', 'Neon Tetra'],
    // Bird: ['The African grey parrot', 'Amazon parrot', 'The blue-crowned conure', 'Bourke’s parrot', 'Caique', 'Canary-winged parakeet', 'Cockatoo', 'crimson rosella', 'Diamond dove', 'Dove', 'Finch', 'Goffin’s Cockatoo', ' Gouldian finch', 'The green-winged macaw', 'Hyacinth macaw', 'Jenday conure', 'Lineolated parakeet', 'Lovebird', 'Meyer’s parrot',
    //     'Orange-Winged Amazon Parrot', 'Pacific parrotlets', 'Parrotlet', 'Pionus parrot', 'Psittacula', 'Rainbow Lory', 'Red-Factor Canary', 'Rosella', 'Scarlet-chested parakeet', 'Society finche', 'Sun Conure', 'Vasa parrot', 'Yellow-collared macaw', 'Zebra finch', 'Alexandrine parakeet', 'Blue-and-gold macaw', 'Blue-headed Pionus', 'Budgie(Pakakeet)',
    //     'Canary', 'Cockatiel', 'Concure', 'Derbyan Parakeet', 'Double Yellow-Headed Amazon Parrot', 'Eclectus', "Fisher's Lovebird", 'Golden-Mantled Rosella', 'Green-Cheeked Concure', "Hahn's Macaw", 'Indian Ring-Necked Parakeet', 'Lilac-Crowned Amazon', 'Lory', 'Macaw', 'Moluccan Cockatoo', 'Owl Finch', 'Parrot', 'Peach-Faced Lovebird', 'Poicephalus', 'Quaker',
    //     'Parakeet', 'Red Lory', 'Red Lory', 'Ring-Necked Dove', 'Scarlet Macaw', 'Senegal Parrot', 'Song Canary', 'Umberella Cockatoo', 'White-Capped Pionus', 'White-Capped Pionus', 'Yellow-Naped Amazon Parrot'],
    // Cat: ['Abyssinian', 'American Bobtail', 'American Curl', 'American Wirehair', 'American Shorthair', 'Balinese-Javanese', 'Balinese', 'Bengal Cat', 'Birman Cat', 'Bombay Cat', 'British Shorthair Cat', 'Burmese Cat', 'Chartreux Cat', 'Cornish Rex Cat', 'Devon Rex Cat', 'Egyptian Mau Cat', 'European Burmese Cat', 'Exotic Shorthair Cat', 'Havana Brown Cat',
    //     'Himalayan Cat', 'Japanese Bobtail Cat', 'Korat Cat', 'LaPerm Cat', 'Maine Coon Cat', 'Manx Cat', 'Munchkin Cat', 'Norwegian Forest Cat', 'Ocicat Cat', 'Oriental Cat', 'Persian Cat', 'Peterbald Cat', 'Pixiebob Cat', 'Ragamuffin Cat', 'Ragdoll Cat', 'Russian Blue Cat', 'Savannah Cat', 'Scottish Fold Cat', 'Selkirk Rex Cat', 'Siamese Cat', 'Siberian Cat',
    //     'Singapura Cat', 'Somali Cat', 'Sphynx Cat', 'Tonkinese Cat', 'Toyger Cat', 'Turkish Angora Cat', 'Turkish Van Cat'],
    // Chinchillas: ['Standard', 'White'],
    // Dog: ['Affenpinscher', 'Afghan Hound', 'Airedale Terrier', 'Akita', 'Alaskan Malamute', 'American Cocker Spaniel', 'Aspin Dog', 'Australian Cattle Dog', 'Australian Kelpie',
    //     'Australian Shepherd', 'Australian Silky Terrier', 'Australian Stumpy Tail Cattle Dog', 'Australian Terrier', 'Basenji', 'Basset Fauve De Bretagne',
    //     'Basset Hound', 'Beagle', 'Bearded Collie', 'Bedlington Terri', 'Belgian Malinois', 'Belgian Shepherd', 'Bernese Mountain Dog', 'Bichon Frise', 'Bloodhound', 'Border Collie',
    //     'Border Terrier', 'Borzoi', 'Boston Terrier', 'Bouvier Des Flandres', 'Boxer', 'Briard', 'British Bulldog', 'Brittany', 'Bull Terrier', 'Bullmastiff', 'Cairn Terrier', 'Bulldog',
    //     'Cavalier King Charles Spaniel', 'Chesapeake Bay Retriever', 'Chihuahua', 'Chinese Crested Dog', 'Chow Chow', 'Clumber Spaniel', 'Cocker Spaniel', 'Collie',
    //     'Curly Coated Retriever', 'Dachshund', 'Dalmatian', 'Dandie Dinmont Terrier', 'Deerhound', 'Dobermann', 'Dogue De Bordeaux', 'English Setter',
    //     'English Springer Spaniel', 'English Toy Terrier', 'Field Spaniel', 'Finnish Spitz', 'Flat Coated Retriever', 'Fox Terrier', 'Foxhound', 'French Bulldog',
    //     'German Shepherd', 'German Short-Haired Pointer', 'German Wirehaired Pointer', 'Golden Retriever', 'Gordon Setter', 'Great Dane', 'Greyhound', 'Griffon Bruxellois', 'Hungarian Vizsla',
    //     'Irish Setter', 'Irish Terrier', 'Irish Water Spaniel', 'Irish Wolfhound', 'Italian Greyhound', 'Jack Russell', 'Japanese Chin', 'Japanese Spitz', 'Keeshond',
    //     'King Charles Spaniel', 'Labrador', 'Labrador Retriever Dog', 'Lakeland Terrier', 'Lhasa Apso', 'Lowchen', 'Maltese', 'Maremma Sheepdog', 'Mastiff',
    //     'Miniature Pinscher', 'Munsterlander', 'Newfoundland', 'Norfolk Terrier', 'Norwich Terrier', 'Nova Scotia Duck Tolling Retriever', 'Old English Sheep Dog',
    //     'Papillon', 'Pekingese', 'Petit Basset Griffon Vendéen', 'Pharaoh Hound', 'Pointer', 'Pomeranian', 'Poodle', 'Portuguese Water Dog', 'Pug', 'Puli',
    //     'Pyrenean Mountain Dog', 'Rhodesian Ridgeback', 'Rottweiler', 'Saint Bernard', 'Saluki', 'Samoyed', 'Schipperke', 'Schnauzer', 'Scottish Terrier',
    //     'Sealyham Terrier', 'Shar Pei', 'Shetland Sheepdog', 'Shih Tzu', 'Siberian Husky', 'Skye Terrier', 'Soft Coated Wheaten Terrier', 'Staffordshire Bull Terrier',
    //     'Sussex Spaniel', 'Swedish Vallhund', 'Tibetan Spaniel', 'Tibetan Terrier', 'Weimaraner', 'Welsh Corgi', 'Welsh Springer Spaniel', 'West Highland White Terrier', 'Whippet', 'Yorkshire Terrier', 'Labrador', 'Poodle'],
    // Ferrets: ['Standard', 'Sable', 'Albino'],
    // Gerbils: ['Mongolian'],
    // Guinea_Pig: ['Abyssinian', 'Peruvian'],
    // Hamsters: ['Syrian', 'Dwarf'],
    // Horse: ['Arabian', 'Thoroghbred', 'Paint', 'Morgan', 'Andalusian', 'Friesian', 'Palomino'],
    // Mice: ['Fancy', 'Petite'],
    // Pigs: ['Vietnamese', 'Miniature'],
    // Rabbit: ['Holland Lop', 'Netherland Dwarf'],
    // Rats: ['Fancy', 'Hairless'],
    // Reptiles: ['Bearded Dragon', 'Gecko'],
    // Squirrel: ['Eastern Gray', 'Red', 'Fox', 'Douglas', 'Western Gray', 'American Red', 'Eastern Chipmunk', 'Flying'],
};

const filteredBreedItems = ref([])

const updateBreeds = () => {
    filteredBreedItems.value = breedOptions[petType.value] || []
}

watch(petType, (newPetType) => {
    if (newPetType) {
        updateBreeds()

    }
});

const checkEdit = () => {
    if (props.editTypeData != null) {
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
    const successMessage = response.data?.message || 'Operation completed successfully.';

    snacMsg.value = successMessage;
    snackbarColor.value = 'success';  // Set the snackbar to display success styling
    isSnackbarVisible.value = true;  // Show the snackbar  //
}

// 👉 drawer close
const closeNavigationDrawer = () => {
    emit('update:isNewPetDrawerOpen', false);
    nextTick(() => {
        refForm.value?.reset()
        refForm.value?.resetValidation()
    });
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

const isAddNewUserDrawerVisible = ref(false);
const onSubmit = async () => {

    refForm.value?.validate().then(async ({ valid }) => {
        if (valid) {
            emit('userData', {

                petType: props.petTypeData ? props.petTypeData.id : null,
                breed: breeds.value,
            })

            if (!isUpdate.value) {
                await axios.post(`/api/auth/dynamic-pet/breed/create/`, {

                    petType: props.petTypeData ? props.petTypeData.id : null,
                    breed: breeds.value,

                },
                    {
                        headers: {
                            Authorization: `Bearer ${accessToken}`,
                            "Content-Type": "application/json"
                        }
                    }
                ).then((response) => {
                    if (response.status === 201) {
                        snacMsg.value = 'Pet breed successfully.'
                        snackbarColor.value = 'success'

                        isUpdate.value = false
                        closeNavigationDrawer()
                        isAddNewUserDrawerVisible.value = true;
                        handleResponseSuccess(response)
                    }
                }).catch((e) => {
                    console.error(e);
                    handleResponseError(e);
                })
            } else {
                await onUpdatePet()
            }
        }
    })
}

const onUpdatePet = async () => {
    try {
        const response = await axios.post(`/api/auth/dynamic-pet/breed/update/`, {

            petType: { id: props.editTypeData ? props.editTypeData.id : null, name: petType.value },
            breed: breeds.value,

        },
            {
                headers: {
                    Authorization: `Bearer ${accessToken}`,
                    "Content-Type": "application/json"
                }
            }
        )
        if (response.status === 200) {
            snacMsg.value = 'Pet breed updated successfully.'
            snackbarColor.value = 'success'

            isUpdate.value = false
            closeNavigationDrawer()
        }
    } catch (error) {
        handleResponseError(error)
    }
}
const newPlanFeatures = ref()
// const addChip = (value) => {
//     console.log('value:', value);

//     // Add the value to breeds if it's not already present
//     if (value && !breeds.value.includes(value)) {
//         breeds.value.push(value);
//         newPlanFeatures.value = filteredItems.value;  // Update newPlanFeatures based on filteredItems
//     }
// };
const filteredItems = ref([])
const addChip = (value) => {
    const item = filteredItems.value.find(obj => obj.breed === value || obj.id === value);
    if (item && !breeds.value.some(b => b.id === item.id)) {
        breeds.value.push(item);
    }
};

const removeChip = (value) => {
    breeds.value = breeds.value.filter((item) => item !== value);
    newPlanFeatures.value.push(value);
};

const handleDrawerModelValueUpdate = val => {
    emit('update:isNewPetDrawerOpen', val)
}
</script>

<template>
    <section>
        <VDialog v-model="props.isNewPetDrawerOpen" max-width="600" max-height="500">
            <DialogCloseBtn @click="closeNavigationDrawer" />
            <PerfectScrollbar :options="{ wheelPropagation: true }">
                <VCard flat class="search-header" :title="isUpdate ? 'Edit' : 'Add Breed'">
                    <VCardText :style="`background: url(${AppSearchHeaderBg});`">
                        <!-- 👉 Form -->
                        <VForm ref="refForm" v-model="isFormValid" @submit.prevent="onSubmit">
                            <VRow>
                                <!-- 👉 Pet Type -->
                                <VCol cols="12">
                                    <AppTextField v-model="petType" label="Pet Type" placeholder="Pet Type"
                                        :rules="[requiredValidator]" :disabled="!isUpdate" />
                                </VCol>

                                <VCol cols="12" md="12">
                                    <AppCombobox v-model="breeds" :items="filteredItems" item-title="breed"
                                        item-value="id" label="Breeds" chips closable-chips multiple
                                        clear-icon="tabler-circle-x">

                                        <template #append>
                                            <VBtn class="mb-3" @click="addChip($event.target.value)">
                                                Add</VBtn>
                                        </template>
                                    </AppCombobox>
                                </VCol>
                                <VSpacer />

                                <VCardText class="d-flex justify-end flex-wrap gap-3">
                                    <VBtn variant="tonal" color="secondary" @click="closeNavigationDrawer">
                                        Close
                                    </VBtn>
                                    <VBtn type="submit" class="me-3">
                                        {{ isUpdate ? 'Update' : 'Submit' }}
                                    </VBtn>
                                </VCardText>

                            </VRow>
                        </VForm>
                    </VCardText>
                </VCard>
            </PerfectScrollbar>
        </VDialog>

        <!-- <SelectBoardingCustomerDrawer v-if="isSelectBoardingCustomerDrawer"
            v-model:isDrawerOpen="isSelectBoardingCustomerDrawer" :userId="route.query.userId" /> -->

        <VSnackbar v-model="isSnackbarVisible" timeout="3000" :color="snackbarColor" location="bottom start"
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

.search-header {
    padding: 2rem !important;
    background-size: cover !important;
}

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
</style>

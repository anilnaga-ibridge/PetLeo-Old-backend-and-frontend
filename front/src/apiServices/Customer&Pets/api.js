import appConfig from "@/services/appConfig";
import axios from "axios";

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


export const addNewCustomer = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Customer/add/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const deleteCustomer = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Customer/delete/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const updateCustomer = async (data, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Customer/update/?id=${data}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchByIdCustomer = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Customer/fetchById/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllCustomers = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Customer/fetchAll/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const switchCustomers = async (userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Customer/switch/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

export const fetchAllPets = async (pk, userId) => {
  try {
    const response = await axios.post(
      `/api/auth/Pet/fetchAll/?pk=${pk}`,
      {},
      {
        headers: {
          Authorization: `Bearer ${accessToken}`,
          "Content-Type": "application/json",
        },
      }
    );
    return response;
  } catch (error) {
    return error;
  }
};

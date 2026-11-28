import PropTypes from 'prop-types';
import { Alert, Button, Modal, ModalFooter, ModalHeader, Table } from 'reactstrap';
import 'bootstrap/dist/css/bootstrap.min.css';
import { useEffect, useState } from 'react';
import { MyForm } from '../components/MyForm';


export function MyTable({ table_name, url, columns, column_names, pk }) {
  MyTable.propTypes = {
    table_name: PropTypes.string.isRequired,
    url: PropTypes.string.isRequired,
    columns: PropTypes.array.isRequired,
    column_names: PropTypes.array.isRequired,
    pk: PropTypes.string.isRequired
  }

  const [state, setState] = useState("loading");
  const [data, setData] = useState([]);
  const [selectedObject, setSelectedObject] = useState(null);
  const [posting, setPosting] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [lastResponse, setLastResponse] = useState(null);
  const [requiredFields, setRequiredFields] = useState(null);


  async function getRequiredFields() {
    let response;
    try {
      response = await fetch(url + "admin/required", { credentials: "include" });
      let dat = await response.json()
      if (!response.ok) {
        console.error(`Response status: ${response.status}`);
      }

      setRequiredFields(dat);
    } catch (error) {
      console.error(error);
    }
    finally {
      let ok = response?.ok;
      if (!ok) {
        let bdy = await response.json();
        let txt = bdy.error ? bdy.error : bdy;
        let msg = ("Failed to get required fields for " + table_name[1] +
          (response ? (" \u{2013} " + (txt)) : ""));
        setLastResponse({ "text": msg, "ok": ok });
      }
    }
  }

  async function getData() {
    let response;
    try {
      setState("loading");
      response = await fetch(url, { credentials: "include" });
      let dat = await response.json()
      if (!response.ok) {
        console.error(`Response status: ${response.status}`);
      }

      setData(dat);
      setState("loaded");
    } catch (error) {
      console.error(error);
    }
    finally {
      let ok = response?.ok;
      if (!ok) {
        let bdy = await response.json();
        let txt = bdy?.error ? bdy.error : bdy;
        console.log(txt);
        let msg = ("Failed to get " + table_name[1] +
          (response ? (" \u{2013} " + (txt)) : ""));
        setLastResponse({ "text": msg, "ok": ok });
      }
    }
    getRequiredFields().catch((e) => console.error(e));
  }

  async function postData(obj) {
    let response;
    try {
      response = await fetch(url, { credentials: "include", method: "POST", body: JSON.stringify(obj), headers: { "Content-Type": "application/json" } });
      if (!response.ok) {
        console.error(`Response status: ${response.status}`);
      }
    } catch (error) {
      console.error(error);
    }
    finally {
      let ok = response?.ok;
      let bdy = await response.json();
      let txt = bdy?.error ? bdy.error : bdy;

      let msg;
      if (ok) {
        msg = ("Successfully created " + table_name[0])
      } else {
        msg = "Failed to create " + table_name[0];
        if (txt) {
          msg += " \u{2013} " + (txt);
        }
      }
      setLastResponse({ "text": msg, "ok": ok });
      getData().catch((e) => console.error(e));
    }
  }

  const setLastResponsePutDelete = async (response, isDelete) => {
    let ok = response?.ok;
    let bdy = await response.json();
    let txt = bdy?.error ? bdy.error : bdy;

    let msg;
    if (ok) {
      msg = (`Successfully ${isDelete ? "deleted" : "updated"} ` + table_name[0] + " " + selectedObject[pk]);
    } else {
      msg = `Failed to ${isDelete ? "delete" : "update"} ` + table_name[0] + " " + selectedObject[pk];
      if (txt) {
        msg += " \u{2013} " + (txt);
      }
    }
    setLastResponse({ "text": msg, "ok": ok });
  }

  async function putData(obj, objPK) {
    let response;
    try {
      let putUrl = url + objPK + "?" + Object.entries(obj).map(
        (kv, i, arr) => kv[0] + "=" + kv[1] + (i < arr.length - 1 ? "&" : ""));
      response = await fetch(putUrl, { credentials: "include", method: "PUT" });
      if (!response.ok) {
        console.error(`Response status: ${response.status}`);
      }
    } catch (error) {
      console.error(error);
    }
    finally {
      if (response.status === 204) {
        setLastResponse({ "text": "", "ok": true });
      } else {
        setLastResponsePutDelete(response, false).catch((e) => console.error(e));
      }
      getData().catch((e) => console.error(e));
    }
  }

  async function deleteData(obj) {
    let response;
    try {
      response = await fetch(url + obj[pk], { credentials: "include", method: "DELETE" });
      if (!response.ok) {
        console.error(`Response status: ${response.status}`);
      }
    } catch (error) {
      console.error(error);
    }
    finally {
      setLastResponsePutDelete(response, true).catch((e) => console.error(e));
      getData().catch((e) => console.error(e));
    }
  }

  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => { getData().catch((e) => console.error(e)) }, []);

  let modalHeader;
  if (posting) {
    modalHeader = "Create a new " + table_name[0];
  } else {
    modalHeader = "Edit " + table_name[0] + " " + (selectedObject ? selectedObject[pk] : "NULL");
  }


  if (state !== "loading") {
    return (<>
      {/* Error */}
      {lastResponse && <Alert
        color={lastResponse.ok ? "success" : "danger"}
        isOpen={lastResponse.text !== ""}
        toggle={() => setLastResponse(null)}
      >
        {lastResponse.text}
      </Alert>}

      {/* Post / Put Modal */}
      <MyForm
        isActive={(posting || selectedObject) && !deleting}
        onClosed={() => { setSelectedObject(null); setPosting(false); }}
        header={modalHeader}
        fields={columns}
        obj={selectedObject}
        field_names={column_names}
        pk={pk}
        onSubmit={(obj, objPK) => {
          (posting ? postData(obj) : putData(obj, objPK)).catch((e) => console.error(e));
          setPosting(false);
          setDeleting(false);
          setSelectedObject(null);
        }}
        required={requiredFields}
      />

      {/* Delete Modal */}
      <Modal isOpen={deleting} onClosed={() => { setSelectedObject(null); setDeleting(false); }}>
        <ModalHeader>Delete {table_name[0]} {(selectedObject ? selectedObject[pk] : "NULL")}?</ModalHeader>
        <ModalFooter>
          <Button onClick={() => { setDeleting(false); setSelectedObject(null); }}>Cancel</Button>
          <Button onClick={() => {
            deleteData(selectedObject).catch((e) => console.error(e));
            setDeleting(false);
            setSelectedObject(null);
          }}
            color="danger">Delete</Button>
        </ModalFooter>
      </Modal>

      {/* Table */}
      <Table hover striped>
        <thead>
          <tr>
            <th>{column_names[columns.indexOf(pk)]}</th>
            {columns.map((k, i) => k === pk ? ("") : (
              <td key={"td" + i}>{column_names[i]}</td>))
            }
            <td><Button color="success" onClick={() => setPosting(true)}>Create {table_name[0]}</Button></td>
          </tr>
        </thead>
        <tbody>
          {data.map((obj) => (
            <tr key={"td" + obj[pk]} onClick={() => setSelectedObject(obj)}>
              <th>{obj[pk]}</th>
              {columns.map((k, i) => k === pk ? ("") : (<td key={"td" + i}>{obj[k]}</td>))}
              <td>
                <Button onClick={() => { setDeleting(true); setSelectedObject(obj); }}
                  color="danger">Delete</Button>
              </td>
            </tr>))}
        </tbody>
      </Table>
    </>);

  } else if (state === "loading") {
    return <h1>Loading...</h1>

  } else if (state === "error") {
    return <>
      {(<h1>An error occured</h1>) && getData()}
    </>
  }

}
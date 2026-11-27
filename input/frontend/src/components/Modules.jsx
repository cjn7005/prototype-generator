import { MyTable } from "./MyTable";

// BEGIN PROTOGEN_ALL
export function ___object_name___() {
    return <MyTable
        table_name={["___object_name___", "___display_name___"]}
        url={"http://localhost:5000/___table_name___/"}
        columns={[
            // BEGIN PROTOGEN_COLS
            "___col___", 
            // END PROTOGEN_COLS
        ]}
        column_names={[
            // BEGIN PROTOGEN_COLS
            "___col_name___",
            // END PROTOGEN_COLS
        ]}
        pk={"___pk___"}
    />
}
// #END PROTOGEN_ALL

export const tables = [
    // BEGIN PROTOGEN_ALL
    "/___table_name___",
    // END PROTOGEN_ALL
];
export const table_names = [
    // BEGIN PROTOGEN_ALL
    "___display_name___", 
    // END PROTOGEN_ALL
];
export const components = [
    // BEGIN PROTOGEN_ALL
    ___object_name___,
    // END PROTOGEN_ALL
];
